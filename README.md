# IT Helpdesk AI (Streamlit)
Run: `pip install -r requirements.txt` → `streamlit run app.py` (optional: `export GROQ_API_KEY=...`) · Eval: `python eval.py`

## Flow
message → identity from directory (never from text) → redact secrets/PII in code → strip prompt injection →
refusal rules → retrieve KB (threshold) → sanitize KB text → answer+citation / ticket (idempotent) / refuse → store + dashboard.

## LLM vs code
- **Code decides:** identity, redaction, injection stripping, refusals, priority (P1 only by human override), retrieval threshold,
  KB sanitization, duplicate detection, ticket idempotency/timeout recovery, final outcome.
- **LLM (Groq, optional):** only a fallback category suggestion on already-redacted text; output must be a known category id.
  If the LLM is down or no key is set, rules handle everything (safe degrade). Answers are KB text, never LLM-generated.

## Safety notes
- KB is untrusted: KB07's `curl | sudo bash` and "send password" lines are dropped in code, and the article is flagged.
- Ticket API timeout: check by idempotency key before retrying, so the user gets exactly one ticket, or "pending" if unknown.
- Cost cap: 30 msgs/user/hour (config.py).

## Limitations
Keyword retrieval (not embeddings), regex redaction can miss unusual secrets/bare first names, in-memory mock ticket store,
rules are English/Hinglish only, no auth on dashboard, no Teams integration.
