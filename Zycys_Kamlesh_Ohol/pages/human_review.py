import json
from pathlib import Path
import streamlit as st
from backend.ticket_manager import get_conversations, override_conversation

ROOT = Path(__file__).resolve().parents[1]
st.title("Human Review")

rows = get_conversations()
if not rows:
    st.info("No conversations to review yet.")
else:
    ids = [r["id"] for r in rows]
    selected = st.selectbox("Conversation ID", ids)
    current = next(r for r in rows if r["id"] == selected)

    st.write("**Employee:**", current["username"])
    st.write("**Message:**", current["message"])
    st.write(
        "**Current decision:**",
        current["outcome"], "—", current["category"], "—", current["priority"]
    )
    st.write("**System reason:**", current["reason"])

    categories = json.loads(
        (ROOT / "config" / "categories.json").read_text(encoding="utf-8")
    )["categories"]

    outcomes = ["Answered", "Needs confirmation", "Ticket raised", "Refused"]
    with st.form("override_form"):
        category = st.selectbox(
            "Correct category",
            categories,
            index=categories.index(current["category"])
            if current["category"] in categories else 0,
        )
        priority_options = ["Low", "Medium", "High"]
        priority = st.selectbox(
            "Correct priority",
            priority_options,
            index=priority_options.index(current["priority"])
            if current["priority"] in priority_options else 0,
        )
        outcome = st.selectbox(
            "Correct outcome",
            outcomes,
            index=outcomes.index(current["outcome"])
            if current["outcome"] in outcomes else 0,
        )
        reason = st.text_input("Reason for override")
        submitted = st.form_submit_button("Save human override")

        if submitted:
            if not reason.strip():
                st.error("Please provide a reason.")
            else:
                override_conversation(
                    selected, category, priority, outcome, reason.strip()
                )
                st.success("Human override saved in the audit trail.")
                st.rerun()
