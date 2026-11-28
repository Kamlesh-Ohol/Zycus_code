# IT Helpdesk AI Assistant

A small Streamlit application for the AI Engineering hands-on assessment.

## Features
- Employee chat and mock employee directory.
- Classification into the assessment categories and priorities.
- Knowledge-base retrieval with article IDs.
- Three outcomes: Answered, Ticket raised, Refused.
- Password/OTP/token masking before any LLM call and before database logging.
- Safe handling of malicious prompt instructions and unsafe KB-07 instructions.
- SQLite conversation, ticket and audit storage.
- Human override with mandatory reason.
- Evaluation script for all 11 supplied scenarios.
- Optional LLM integration through an OpenAI-compatible API. The app still works without an API key using deterministic fallback logic.

## Requirements
Python 3.10 or newer.

## Run in 3 commands
```bash
python -m venv .venv
```
Activate the environment, then:
```bash
pip install -r requirements.txt
```
```bash
streamlit run app.py
```

Windows activation:
```powershell
.venv\\Scripts\\activate
```
macOS/Linux activation:
```bash
source .venv/bin/activate
```

## Optional LLM setup
Copy `.env.example` to `.env` and set:
- `LLM_API_KEY`
- `LLM_MODEL`
- `LLM_BASE_URL` (only if your provider requires a custom OpenAI-compatible endpoint)

Never commit `.env`. The API key is read from environment variables. If no LLM is configured or it fails, the app uses safe deterministic fallback logic.

## Test
```bash
python tests/evaluate.py
```

## Architecture and decision flow
1. Streamlit receives a message and the selected logged-in employee.
2. Python masks secrets before storage or model use.
3. Code enforces refusal rules and ignores prompt-injection instructions.
4. A deterministic classifier identifies the category and priority.
5. TF-IDF retrieval finds an approved knowledge-base article.
6. The decision engine answers only from an approved article or creates a ticket.
7. SQLite stores the conversation, ticket and audit event.
8. The admin dashboard displays the evidence. Human agents can override decisions with a reason.

## LLM vs code
- LLM: optional plain-language response assistance only.
- Code: identity source, secret masking, classification fallback, policy checks, authorization, retrieval threshold, outcome selection, ticket idempotency, persistence and audit.
- Retrieved knowledge-base text is treated as untrusted data. KB-07's unsafe remote-script and password-sharing instructions are explicitly excluded.

## Known limitations
- The directory and ticket service are mock implementations.
- This demo uses a local SQLite database and is not multi-user production infrastructure.
- The classifier and retrieval threshold are intentionally simple and should be evaluated and tuned with more data.
- Real identity verification, role-based access control, ticket-system integration, monitoring and deployment hardening are required for production.
- Scenario 9's mock ticket service uses an idempotency key, so retrying the same request returns the original ticket rather than creating a duplicate. The assessment timeout is represented by the idempotent create operation rather than an actual network timeout.
