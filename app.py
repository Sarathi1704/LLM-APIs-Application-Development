import os
import streamlit as st
from google import genai
from google.genai import types
from google.genai.errors import APIError

st.set_page_config(page_title="LLM Chat Assistant", page_icon="💬", layout="centered")

st.title("💬 LLM Chat Assistant")
st.caption("A Python chat application powered by the Gemini API.")

def get_api_key():
    try:
        key = st.secrets.get("GEMINI_API_KEY", "")
        if key:
            return key
    except Exception:
        pass
    return os.getenv("GEMINI_API_KEY", "")

api_key = get_api_key()

with st.sidebar:
    st.header("⚙️ Chat Settings")
    model_name = st.selectbox("Model", ["gemini-3.5-flash-lite"], index=0)
    temperature = st.slider("Temperature", 0.0, 1.0, 0.7, 0.1)
    max_tokens = st.slider("Maximum output tokens", 128, 2048, 512, 128)
    custom_instruction = st.text_area(
        "Custom instructions",
        value="You are a helpful, clear, and friendly AI assistant. Give accurate answers.",
        height=120
    )
    json_mode = st.checkbox("Request JSON response")
    if st.button("Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.last_usage = None
        st.rerun()
    st.divider()
    st.caption("API keys are read from Streamlit secrets or the GEMINI_API_KEY environment variable. Never place keys in source code or GitHub.")

if "messages" not in st.session_state:
    st.session_state.messages = []
if "last_usage" not in st.session_state:
    st.session_state.last_usage = None

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if not api_key:
    st.info("Add GEMINI_API_KEY in Streamlit secrets to enable live AI responses. The chat interface is ready.")
    st.markdown("For local use, set the `GEMINI_API_KEY` environment variable. For deployment, add it under the app's Secrets settings.")

prompt = st.chat_input("Ask me anything...")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    if not api_key:
        reply = "API key is not configured yet. Add GEMINI_API_KEY in the app Secrets settings, then try again."
        with st.chat_message("assistant"):
            st.warning(reply)
        st.session_state.messages.append({"role": "assistant", "content": reply})
    else:
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    client = genai.Client(api_key=api_key)
                    history = []
                    for item in st.session_state.messages[:-1]:
                        role = "user" if item["role"] == "user" else "model"
                        history.append(
                            types.Content(
                                role=role,
                                parts=[types.Part.from_text(text=item["content"])]
                            )
                        )

                    config_args = {
                        "system_instruction": custom_instruction,
                        "temperature": temperature,
                        "max_output_tokens": max_tokens,
                    }
                    if json_mode:
                        config_args["response_mime_type"] = "application/json"

                    chat = client.chats.create(
                        model=model_name,
                        config=types.GenerateContentConfig(**config_args),
                        history=history
                    )
                    response = chat.send_message(prompt)
                    reply = response.text or "The model returned an empty response."
                    st.markdown(reply)

                    usage = getattr(response, "usage_metadata", None)
                    if usage:
                        st.session_state.last_usage = {
                            "Input tokens": getattr(usage, "prompt_token_count", 0) or 0,
                            "Output tokens": getattr(usage, "candidates_token_count", 0) or 0,
                            "Total tokens": getattr(usage, "total_token_count", 0) or 0,
                        }
                    st.session_state.messages.append({"role": "assistant", "content": reply})

                except APIError as exc:
                    reply = f"Gemini API error: {exc}. Check your API key, model access, quota, and internet connection."
                    st.error(reply)
                    st.session_state.messages.append({"role": "assistant", "content": reply})
                except Exception as exc:
                    reply = f"Unexpected error: {exc}"
                    st.error(reply)
                    st.session_state.messages.append({"role": "assistant", "content": reply})

if st.session_state.last_usage:
    st.divider()
    st.subheader("📊 Latest token usage")
    cols = st.columns(3)
    for col, (label, value) in zip(cols, st.session_state.last_usage.items()):
        col.metric(label, value)

with st.expander("💡 API cost and safety notes"):
    st.write(
        "This app limits output tokens and displays token usage when returned by the API. "
        "Actual charges depend on the selected model and current provider pricing. "
        "Check your Google AI Studio usage dashboard and quotas; do not assume usage is free."
    )
