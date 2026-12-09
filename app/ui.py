import streamlit as st
import requests
import uuid


st.set_page_config(
    page_title="DineMate | Restaurant Assistant",
    page_icon="🍽️",
    layout="centered"
)

API_URL = "http://localhost:8000/chat"


st.markdown("""
<style>
    .stApp {
        background-color: #101820;
    }

    .main-title {
        font-size: 38px;
        font-weight: 750;
        color: #F4F1DE;
        text-align: center;
        margin-bottom: 5px;
    }

    .subtitle {
        color: #B8C2CC;
        text-align: center;
        font-size: 15px;
        margin-bottom: 25px;
    }

    .stChatMessage {
        border-radius: 14px;
        padding: 12px;
    }

    [data-testid="stSidebar"] {
        background-color: #192630;
    }

    .footer {
        color: #9CA3AF;
        text-align: center;
        font-size: 12px;
        margin-top: 25px;
    }

    div.stButton > button {
        border-radius: 10px;
        border: 1px solid #64748b;
    }
</style>
""", unsafe_allow_html=True)

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Welcome to DineMate! 🍽️\n\n"
                "I can help you find a table and make a restaurant booking.\n\n"
                "Tell me your party size, date, time and seating preference!"
            )
        }
    ]

with st.sidebar:
    st.title("🍽️ DineMate")

    st.caption("Your personal restaurant assistant")

    st.divider()

    st.subheader("Conversation")

    st.caption("Session ID")
    st.code(st.session_state.session_id[:18] + "...")

    if st.button("🗑️ Clear conversation", use_container_width=True):
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "Hello again! How can I help you book a table?"
            }
        ]
        st.session_state.session_id = str(uuid.uuid4())
        st.rerun()

    st.divider()

    st.subheader("How it works")

    st.markdown("""
    1. Tell me your booking requirements.
    2. I'll understand your request.
    3. I'll check mock availability.
    4. I'll guide you through the booking.
    """)

    st.divider()

    st.caption("⚙️ Backend: FastAPI")
    st.caption("💬 Frontend: Streamlit")
    st.caption("🧪 Prototype: Mock reservations")

st.markdown(
    '<div class="main-title">🍽️ DineMate</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Your smart restaurant table booking assistant'
    '</div>',
    unsafe_allow_html=True
)

st.divider()

st.markdown("#### ✨ Try asking")

col1, col2 = st.columns(2)

if "suggested_prompt" not in st.session_state:
    st.session_state.suggested_prompt = None

with col1:
    if st.button("👥 Table for 4 tonight", use_container_width=True):
        st.session_state.suggested_prompt = (
            "Book a table for 4 tonight at 7 PM"
        )

with col2:
    if st.button("🪟 Window seating", use_container_width=True):
        st.session_state.suggested_prompt = (
            "I would prefer a window seat"
        )

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input(
    "Tell me your restaurant booking requirements..."
)

if st.session_state.suggested_prompt:
    prompt = st.session_state.suggested_prompt
    st.session_state.suggested_prompt = None

if prompt:

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):

        with st.spinner("Understanding your request..."):

            try:
                response = requests.post(
                    API_URL,
                    json={
                        "session_id": st.session_state.session_id,
                        "message": prompt
                    },
                    timeout=30
                )

                response.raise_for_status()

                data = response.json()
                answer = data.get(
                    "reply",
                    "Sorry, I couldn't process your request."
                )

            except requests.exceptions.ConnectionError:
                answer = (
                    "⚠️ **Backend unavailable**\n\n"
                    "Please start the FastAPI server and try again."
                )

            except requests.exceptions.Timeout:
                answer = (
                    "⏳ The server took too long to respond. "
                    "Please try again."
                )

            except (requests.exceptions.RequestException, ValueError):
                answer = (
                    "⚠️ Something went wrong while communicating "
                    "with the booking service."
                )

            except Exception:
                answer = "⚠️ An unexpected error occurred."

        st.markdown(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

st.markdown(
    '<div class="footer">'
    'DineMate · Restaurant Booking Assistant · '
    'Prototype only — no real reservation is made.'
    '</div>',
    unsafe_allow_html=True
)
