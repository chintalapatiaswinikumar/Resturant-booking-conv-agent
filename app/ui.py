import streamlit as st
import requests
import uuid

st.set_page_config(page_title="Restaurant Booking Assistant", page_icon="🍽️")
st.title("🍽️ Restaurant Table Booking Assistant")
st.caption("NLP POC · Mock availability · No real reservation is made")

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hi! Tell me your party size, date, time and seating preference. Example: Book a table for 4 tomorrow at 7 pm by the window."}
    ]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

if prompt := st.chat_input("Type your booking request..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)
    try:
        response = requests.post("http://localhost:8000/chat",
            json={"session_id": st.session_state.session_id, "message": prompt}, timeout=10)
        answer = response.json()["reply"]
    except Exception:
        answer = "Cannot reach the API. Start the FastAPI server first (see README)."
    st.session_state.messages.append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        st.write(answer)
