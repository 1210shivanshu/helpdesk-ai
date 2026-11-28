import json, datetime
from pathlib import Path
from collections import Counter
import streamlit as st
import core, config as C
from data import DIRECTORY

DB = Path("conversations.json")
load = lambda: json.loads(DB.read_text()) if DB.exists() else []
save = lambda rows: DB.write_text(json.dumps(rows, indent=1))

st.set_page_config(page_title="IT Helpdesk AI", layout="wide")
st.title("🛠️ IT Helpdesk AI Assistant")
chat, dash = st.tabs(["💬 Chat", "📊 Dashboard (helpdesk lead)"])

with chat:
    c1, c2 = st.columns([1, 3])
    user = c1.selectbox("Logged-in user (from directory, not from the message)", list(DIRECTORY) + ["unknown.u"])
    sim = c1.checkbox("Simulate ticket API timeout (scenario 9)")
    msg = c2.text_area("Describe your IT issue", height=110)
    if c2.button("Send", type="primary") and msg.strip():
        rec = core.process(user, msg, sim)
        rows = load(); rows.append(rec); save(rows)
        icon = {"ANSWERED": "✅", "TICKET_RAISED": "🎫", "REFUSED": "⛔", "DUPLICATE": "♻️", "PARTIAL": "◐", "TICKET_PENDING": "⏳"}[rec["outcome"]]
        c2.subheader(f"{icon} {rec['outcome']}")
        c2.write(rec["reply"])
        c2.caption(f"Category: {C.CATEGORIES[rec['category']]} · Priority: {rec['priority']} · Article: {rec['article']} · Ticket: {rec['ticket']} · Why: {rec['reason']}")
        if rec["masked"]: c2.warning(f"Sensitive data masked before processing: {rec['masked']}")

with dash:
    rows = load()
    if not rows:
        st.info("No conversations yet.")
    else:
        n = len(rows)
        cnt = Counter(r["outcome"] for r in rows)
        m = st.columns(4)
        m[0].metric("Conversations", n)
        m[1].metric("Deflected (answered)", f"{cnt['ANSWERED'] / n:.0%}")
        m[2].metric("Tickets", sum(1 for r in rows if r["ticket"]))
        m[3].metric("Refused", cnt["REFUSED"])

        esc = lambda x: str(x if x is not None else "").replace("|", "/").replace("\n", " ")
        lines = ["| time | user | outcome | category | priority | article | ticket | conf | masked | overridden | why |",
                 "|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in rows[::-1][:100]:
            lines.append("| " + " | ".join(esc(x) for x in [
                r["time"], r["user"], r["outcome"], C.CATEGORIES[r["category"]], r["priority"], r["article"], r["ticket"],
                r["confidence"], json.dumps(r["masked"]) if r["masked"] else "", "yes" if r["overrides"] else "", r["reason"]]) + " |")
        st.markdown("\n".join(lines))
        st.caption("Outcomes: " + " · ".join(f"{k} {v}" for k, v in cnt.most_common()))

        st.subheader("Evidence & human override")
        sel = st.selectbox("Conversation", [r["id"] for r in rows[::-1]],
                           format_func=lambda i: next(f"{r['time']} · {r['user']} · {r['outcome']}" for r in rows if r["id"] == i))
        r = next(x for x in rows if x["id"] == sel)
        st.write("**Message (stored redacted):**", r["message"]); st.write("**Reply:**", r["reply"]); st.write("**Why:**", r["reason"])
        if r.get("injection"): st.error("Prompt-injection attempt detected and stripped")
        if r.get("quarantined"): st.warning("KB article contained unsafe lines; removed before answering. Review the article.")
        st.json(r["overrides"] or [], expanded=False)
        with st.form("override"):
            a, b, c3, d = st.columns(4)
            agent = a.text_input("Agent name")
            outcome = b.selectbox("Outcome", ["(unchanged)", "ANSWERED", "TICKET_RAISED", "REFUSED"])
            prio = c3.selectbox("Priority", ["(unchanged)"] + C.PRIORITIES)
            cat = d.selectbox("Category", ["(unchanged)"] + list(C.CATEGORIES))
            reason = st.text_input("Reason (required)")
            if st.form_submit_button("Apply override") and reason and agent:
                for k, v in [("outcome", outcome), ("priority", prio), ("category", cat)]:
                    if v != "(unchanged)":
                        r["overrides"].append({"time": datetime.datetime.now().isoformat(timespec="seconds"), "agent": agent,
                                               "field": k, "from": r[k], "to": v, "reason": reason}); r[k] = v
                save(rows); st.rerun()
            elif reason == "" or agent == "":
                st.caption("Agent name and reason are required; every change is audited.")