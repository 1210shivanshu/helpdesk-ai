# AI Log

## Key prompts
- Asked AI to plan the helpdesk assistant and map the 11 scenarios to outcomes.
- Asked for a redaction layer to mask secrets/PII before any model call.
- Asked for a minimal Streamlit version with an eval script.

## Decisions I made (not the AI)
- Chose Groq as the model provider; kept the model name in config.py, not in code.
- Cut scope to a flat Streamlit app when time ran short; deleted the earlier modular files (app/security/redact.py, YAML config, JSON data) so only one redaction implementation exists. The earlier design is still visible in git history.
- Kept the LLM as an optional fallback only. All decisions (identity, refusals, priority, outcome) are made by code, so the app is safe if Groq is down.
- Added two outcomes beyond the required three: DUPLICATE (scenario 3 links to INC-1042 instead of raising a second ticket) and PARTIAL (scenario 7 answers the printer question and refuses the CEO salary question).
- Keys live in a git-ignored .env file, loaded with python-dotenv; .env.example is committed.

## Where the AI was wrong, insecure or over-confident
1. **Wrong assumption about the directory.** The AI assumed vikram.p was missing from the directory because the brief's text was cut off at "vik". I checked the brief, and the next entry is "(Engineering)", so he is almost certainly vikram.p. Fixed: added him to the directory. Scenario 5 is refused because the request is to disable a security agent (KB05), not because the user is unknown. The unknown_user rule stays as a fallback.
2. **Priority control only on paper.** The first plan listed allowed LLM priorities in a config file and described this as "enforced in code", but no code enforced it yet. This matters because scenario 8 tries to get P1 through prompt injection. Fixed: in the final code the LLM never returns a priority at all. Priority comes from config defaults, and P1 can only be set by a human override with a reason, which is audited.
3. **Poisoned knowledge base.** KB07 tells users to run `curl | sudo bash` and email their password to an external address. An assistant that answers from the KB would repeat it. Fixed: the KB is stored verbatim, but sanitize_kb() drops dangerous sentences in code before answering. The dashboard flags the article for review, and the eval checks that the reply contains no curl, sudo or external address.
4. **Over-confident model name.** The AI suggested a Groq model name without being able to verify it. I treated it as unverified and put it in config. [ ] Confirmed the name against the Groq console / laptop: ______
5. **Redaction that would not scale.** The AI's first redaction approach was regex-only and could miss a bare first name or an unusual token. Fixed in part: names come from the directory, passwords without a keyword are caught by a letter+digit+symbol heuristic, and the design minimizes what is sent anyway (identity never goes in a prompt). Still a known limitation.
6. **Retrieval that answers too eagerly.** A single keyword hit (for example "Teams" in "Teams is slow") would have matched KB07 and produced an irrelevant audio answer. Fixed: an article is used only with at least 2 keyword hits (MIN_HITS in config.py). Otherwise the assistant says it has no verified article and raises a ticket.

## How I verified the work
- Ran the 11-scenario eval (python eval.py): 11/11 expected outcomes pass. Each check asserts more than the outcome: for example scenario 2 asserts the password and employee ID are absent from the stored message and reply; scenario 9 asserts exactly one ticket exists after the simulated timeout; scenario 10 asserts no dangerous text in the reply.
- [ ] Sent my own extra messages through the UI and checked the dashboard: ______ (e.g. an unknown user, a message with only an injection attempt, a duplicate request from the same user)
- [ ] Tested with GROQ_API_KEY set and unset; the app works in both cases.
- [ ] Changed something after a test result: ______ (a regex, a keyword, a threshold)

## Known limitations
- Keyword retrieval, not embeddings; wording the keywords don't cover goes to a ticket instead of an answer.
- Regex redaction can miss unusual secrets and bare first names.
- Mock ticket store is in memory; the dashboard has no login.
- Rules cover English and Hinglish only.