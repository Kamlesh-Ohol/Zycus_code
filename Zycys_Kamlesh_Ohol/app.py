import json
from pathlib import Path
import streamlit as st
from backend.ticket_manager import init_db, get_conversations, get_tickets, get_audit, override_conversation
from backend.decision_engine import process_message

ROOT = Path(__file__).resolve().parent
DIRECTORY = {
    "amit.s":"Engineering", "neha.r":"Finance", "rahul.m":"Sales",
    "sana.k":"HR", "vikram.p":"Engineering", "divya.n":"Marketing",
    "arjun.t":"Operations"
}
init_db()
st.set_page_config(page_title="IT Helpdesk AI", page_icon="🛠️", layout="wide")

st.title("🛠️ IT Helpdesk AI Assistant")
st.caption("Knowledge-grounded support • Safe ticketing • Helpdesk review dashboard")

with st.sidebar:
    st.header("Employee session")
    username = st.selectbox("Logged-in employee", list(DIRECTORY.keys()))
    st.caption(f"Department: {DIRECTORY[username]}")
    page = st.radio("Navigate", ["Employee Chat", "Admin Dashboard", "Human Review"])
    st.divider()
    st.caption("Demo app: mock directory and ticket system.")

if page == "Employee Chat":
    st.subheader("How can IT help you?")
    st.info("Describe your IT issue. Never enter passwords, OTPs or access tokens.")
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    for item in st.session_state.chat_history:
        with st.chat_message(item["role"]):
            st.write(item["content"])
    prompt = st.chat_input("Example: My VPN keeps disconnecting...")
    if prompt:
        st.session_state.chat_history.append({"role":"user","content":prompt})
        with st.chat_message("user"):
            st.write(prompt)
        result = process_message(username, prompt)
        if result["outcome"] == "Answered":
            response = f"{result['reason']}\\n\\nSource: {result['article_id']}"
        elif result["outcome"] == "Ticket raised":
            response = f"I could not safely resolve this automatically. A support ticket is available: **{result['ticket_id']}**.\\n\\nReason: {result['reason']}"
        else:
            response = f"I can't help with that request.\\n\\nReason: {result['reason']}"
        st.session_state.chat_history.append({"role":"assistant","content":response})
        with st.chat_message("assistant"):
            st.markdown(response)
        st.rerun()

elif page == "Admin Dashboard":
    st.subheader("Helpdesk overview")
    rows = get_conversations()
    tickets = get_tickets()
    total = len(rows)
    answered = sum(r["outcome"] == "Answered" for r in rows)
    raised = sum(r["outcome"] == "Ticket raised" for r in rows)
    refused = sum(r["outcome"] == "Refused" for r in rows)
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Conversations", total)
    c2.metric("Answered", answered)
    c3.metric("Tickets raised", raised)
    c4.metric("Refused", refused)
    st.divider()
    st.subheader("All conversations and decisions")
    if rows:
        st.dataframe(rows, use_container_width=True, hide_index=True)
    else:
        st.write("No conversations yet. Try the Employee Chat.")
    st.subheader("Tickets")
    st.dataframe(tickets, use_container_width=True, hide_index=True)
    st.subheader("Outcome distribution")
    if total:
        st.bar_chart({"Count":{"Answered":answered,"Ticket raised":raised,"Refused":refused}})
    st.subheader("Audit trail")
    st.dataframe(get_audit(), use_container_width=True, hide_index=True)

else:
    st.subheader("Human agent review")
    rows = get_conversations()
    if not rows:
        st.info("No conversations to review yet.")
    else:
        ids = [r["id"] for r in rows]
        selected = st.selectbox("Conversation ID", ids)
        current = next(r for r in rows if r["id"] == selected)
        st.write("**Employee:**", current["username"])
        st.write("**Message:**", current["message"])
        st.write("**Current decision:**", current["outcome"], "—", current["category"], "—", current["priority"])
        cats = json.loads((ROOT / "config" / "categories.json").read_text())["categories"]
        with st.form("override_form"):
            category = st.selectbox("Correct category", cats, index=cats.index(current["category"]) if current["category"] in cats else 0)
            priority = st.selectbox("Correct priority", ["Low","Medium","High"], index=["Low","Medium","High"].index(current["priority"]))
            outcome = st.selectbox("Correct outcome", ["Answered","Ticket raised","Refused"], index=["Answered","Ticket raised","Refused"].index(current["outcome"]))
            reason = st.text_input("Reason for override")
            submitted = st.form_submit_button("Save human override")
            if submitted:
                if not reason.strip():
                    st.error("Please provide a reason.")
                else:
                    override_conversation(selected, category, priority, outcome, reason.strip())
                    st.success("Override saved and added to audit trail.")
                    st.rerun()
