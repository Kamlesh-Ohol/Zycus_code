import streamlit as st
from backend.decision_engine import process_message

DIRECTORY = {
    "amit.s": "Engineering",
    "neha.r": "Finance",
    "rahul.m": "Sales",
    "sana.k": "HR",
    "vikram.p": "Engineering",
    "divya.n": "Marketing",
    "arjun.t": "Operations",
}

st.title("Employee IT Helpdesk")
st.caption("Describe your IT issue. Never enter passwords, OTPs or access tokens.")

username = st.selectbox("Logged-in employee", list(DIRECTORY.keys()))
st.caption(f"Department: {DIRECTORY[username]}")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

for item in st.session_state.chat_history:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])

prompt = st.chat_input("Example: My VPN keeps disconnecting...")
if prompt:
    st.session_state.chat_history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    result = process_message(username, prompt)

    if result["outcome"] == "Answered":
        response = f"{result['reason']}\\n\\nSource: {result['article_id']}"
    elif result["outcome"] == "Ticket raised":
        response = (
            f"Your support ticket has been created: **{result['ticket_id']}**."
            f"\\n\\nReason: {result['reason']}"
        )
    elif result["outcome"] == "Needs confirmation":
        response = result["reason"]
    else:
        response = f"I can't help with that request.\\n\\nReason: {result['reason']}"

    st.session_state.chat_history.append(
        {"role": "assistant", "content": response}
    )
    with st.chat_message("assistant"):
        st.markdown(response)
    st.rerun()
