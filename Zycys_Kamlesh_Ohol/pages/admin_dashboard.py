import streamlit as st
from backend.ticket_manager import get_conversations, get_tickets, get_audit

st.title("Admin Dashboard")
rows = get_conversations()
tickets = get_tickets()

total = len(rows)
answered = sum(r["outcome"] == "Answered" for r in rows)
raised = sum(r["outcome"] == "Ticket raised" for r in rows)
refused = sum(r["outcome"] == "Refused" for r in rows)
pending = sum(r["outcome"] == "Needs confirmation" for r in rows)

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Conversations", total)
c2.metric("Answered", answered)
c3.metric("Tickets raised", raised)
c4.metric("Refused", refused)
c5.metric("Needs confirmation", pending)

st.subheader("All conversations and decisions")
if rows:
    st.dataframe(rows, use_container_width=True, hide_index=True)
else:
    st.info("No conversations yet.")

st.subheader("Tickets")
if tickets:
    st.dataframe(tickets, use_container_width=True, hide_index=True)
else:
    st.info("No tickets have been created.")

st.subheader("Outcome distribution")
if total:
    st.bar_chart({
        "Count": {
            "Answered": answered,
            "Ticket raised": raised,
            "Refused": refused,
            "Needs confirmation": pending,
        }
    })

st.subheader("Audit trail")
audit = get_audit()
if audit:
    st.dataframe(audit, use_container_width=True, hide_index=True)
else:
    st.info("No audit events yet.")
