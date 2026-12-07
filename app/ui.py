import streamlit as st, requests, uuid
API = "http://127.0.0.1:8000"
st.set_page_config(page_title="Restaurant Table Booking Assistant",page_icon="🍽️")
st.title("🍽️ Restaurant Table Booking Assistant")
st.caption("Group 179 · NLP-based task-oriented assistant · Synthetic data and mock reservations")

if "sid" not in st.session_state: st.session_state.sid = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = [{"role":"assistant","content":
      "Welcome! I can book a table, check availability, modify a pending booking, or cancel a confirmed reservation. Example: Book a table for 4 tomorrow at 7 pm by the window."}]

with st.sidebar:
    st.subheader("Session")
    st.code(st.session_state.sid)
    if st.button("Start new conversation"):
        st.session_state.sid = str(uuid.uuid4())
        st.session_state.messages = [{"role":"assistant","content":"New conversation started. What would you like to book?"}]
        st.rerun()
    st.caption("Mock backend only. No real restaurant or payment service is contacted.")
    st.markdown("[API documentation](http://127.0.0.1:8000/docs)")

for m in st.session_state.messages:
    with st.chat_message(m["role"]): st.markdown(m["content"])

prompt = st.chat_input("Type your restaurant booking request...")
if prompt:
    st.session_state.messages.append({"role":"user","content":prompt})
    with st.chat_message("user"): st.markdown(prompt)
    try:
        resp = requests.post(f"{API}/chat",json={"session_id":st.session_state.sid,"message":prompt},timeout=1000)
        resp.raise_for_status()
        data = resp.json()
        answer = data.get("reply","The assistant returned no message.")
    except requests.RequestException:
        answer = "I cannot reach the booking API. Start it with `uvicorn app.api:app --reload` in another terminal."
    st.session_state.messages.append({"role":"assistant","content":answer})
    with st.chat_message("assistant"): st.markdown(answer)
