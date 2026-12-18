# Module 03 – Project Report

## Project
LLM Chat Assistant using Python, Streamlit, and Gemini API.

## Objective
Build a simple AI chat application that accepts user input, sends it to an LLM API, displays the response, and retains conversation context.

## Concepts demonstrated
1. API authentication through a secret/environment variable.
2. System instructions and user/model chat messages.
3. Conversation history maintained in the Streamlit session.
4. Temperature and maximum output token controls.
5. Optional JSON response mode.
6. API error handling.
7. Token usage display and basic cost-awareness.

## Security
The API key is not stored in source code. Local secrets and `.env` files are excluded through `.gitignore`. For Streamlit Community Cloud, configure the key in app Secrets.

## Testing checklist
- [ ] Install dependencies successfully.
- [ ] Add a valid Gemini API key securely.
- [ ] Ask a simple question and receive a response.
- [ ] Ask a follow-up question and verify context is retained.
- [ ] Change temperature and maximum output tokens.
- [ ] Test JSON response mode.
- [ ] Verify token usage appears when returned by the API.
- [ ] Test invalid/missing API key behavior.
- [ ] Deploy and test the live website.

## Notes
A real API key and internet connection are required for live model responses. Actual API pricing and quota depend on the provider, account, and model.
