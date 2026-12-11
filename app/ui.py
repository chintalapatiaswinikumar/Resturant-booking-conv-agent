
import streamlit as st
import requests
import uuid

# ==============================
# PAGE CONFIGURATION
# ==============================

st.set_page_config(
    page_title="DineMate | Restaurant Assistant",
    page_icon="🍽️",
    layout="centered"
)

API_URL = "http://127.0.0.1:8000/chat"

# ==============================
# CUSTOM CSS
# ==============================

st.markdown("""

<style>
    /* Main application background */
    .stApp {
        background-color: #F7F8FA;
        color: #1F2937;
    }

    /* Main title */
    .main-title {
        font-size: 38px;
        font-weight: 750;
        color: #173B35;
        text-align: center;
        margin-bottom: 5px;
    }

    /* Subtitle */
    .subtitle {
        color: #64748B;
        text-align: center;
        font-size: 15px;
        margin-bottom: 25px;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #EAF0ED;
    }

    /* Chat messages */
    [data-testid="stChatMessage"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 12px;
    }

    /* General text */
    .stMarkdown,
    .stCaption,
    label,
    p,
    li {
        color: #1F2937;
    }

    /* Footer */
    .footer {
        color: #64748B;
        text-align: center;
        font-size: 12px;
        margin-top: 25px;
    }

    /* Buttons */
    div.stButton > button {
        border-radius: 10px;
        border: 1px solid #CBD5E1;
        background-color: #FFFFFF;
        color: #173B35;
        font-weight: 600;
    }

    div.stButton > button:hover {
        border-color: #0F766E;
        color: #0F766E;
    }

    /* Chat input */
    [data-testid="stChatInput"] {
        background-color: #FFFFFF;
        border-radius: 12px;
    }

    /* Code blocks */
    [data-testid="stCode"] {
        background-color: #E9EEF2;
    }
</style>
""", unsafe_allow_html=True)

# ==============================
# SESSION STATE
# ==============================

if "sid" not in st.session_state:
    st.session_state.sid = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Welcome to DineMate! 🍽️\n\n"
                "I can help you book a table, check availability, "
                "modify a pending booking, or cancel a confirmed reservation.\n\n"
                "Tell me your party size, date, time and seating preference!"
            )
        }
    ]

if "suggested_prompt" not in st.session_state:
    st.session_state.suggested_prompt = None

# ==============================
# SIDEBAR
# ==============================

with st.sidebar:

    st.title("🍽️ DineMate")

    st.caption("Your personal restaurant assistant")

    st.divider()

    st.subheader("Conversation")

    st.caption("Session ID")
    st.code(st.session_state.sid)

    if st.button("🗑️ Clear conversation", use_container_width=True):

        st.session_state.sid = str(uuid.uuid4())

        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "New conversation started! "
                    "How can I help you today?"
                )
            }
        ]

        st.rerun()

    st.divider()

    st.subheader("How it works")

    st.markdown("""
    1. Share your booking requirements.
    2. I'll understand your request.
    3. I'll check mock availability.
    4. I'll help manage your reservation.
    """)

    st.divider()

    st.caption("⚙️ Backend: FastAPI")
    st.caption("💬 Frontend: Streamlit")
    st.caption("🧠 NLP-based conversational agent")
    st.caption("🧪 Synthetic data and mock reservations")

    st.divider()

    st.markdown(
        "[📘 API Documentation](http://127.0.0.1:8000/docs)"
    )

# ==============================
# MAIN HEADER
# ==============================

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

# ==============================
# SUGGESTED PROMPTS
# ==============================

st.markdown("#### ✨ Try asking")

col1, col2 = st.columns(2)

with col1:

    if st.button(
        "👥 Table for 4 tonight",
        use_container_width=True
    ):
        st.session_state.suggested_prompt = (
            "Book a table for 4 tonight at 7 PM"
        )

with col2:

    if st.button(
        "🪟 Window seating",
        use_container_width=True
    ):
        st.session_state.suggested_prompt = (
            "I would prefer a window seat"
        )

# ==============================
# CHAT HISTORY
# ==============================

for msg in st.session_state.messages:

    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ==============================
# CHAT INPUT
# ==============================

prompt = st.chat_input(
    "Type your restaurant booking request..."
)

if st.session_state.suggested_prompt:

    prompt = st.session_state.suggested_prompt

    st.session_state.suggested_prompt = None

# ==============================
# BACKEND COMMUNICATION
# ==============================

if prompt:

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):

        with st.spinner("Processing your booking request..."):

            try:

                response = requests.post(
                    API_URL,
                    json={
                        "session_id": st.session_state.sid,
                        "message": prompt
                    },
                    timeout=30
                )

                response.raise_for_status()

                data = response.json()

                answer = data.get(
                    "reply",
                    "The assistant returned no message."
                )

            except requests.exceptions.ConnectionError:

                answer = (
                    "⚠️ **Backend unavailable**\n\n"
                    "Please start the FastAPI server using:\n\n"
                    "`uvicorn app.api:app --reload`"
                )

            except requests.exceptions.Timeout:

                answer = (
                    "⏳ The server took too long to respond. "
                    "Please try again."
                )

            except requests.exceptions.HTTPError as e:

                answer = (
                    f"⚠️ API returned an HTTP error: {e}"
                )

            except requests.exceptions.RequestException:

                answer = (
                    "⚠️ Something went wrong while communicating "
                    "with the booking API."
                )

            except ValueError:

                answer = (
                    "⚠️ Invalid JSON response received from the API."
                )

            except Exception:

                answer = "⚠️ An unexpected error occurred."

        st.markdown(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

# ==============================
# FOOTER
# ==============================

st.markdown(
    '<div class="footer">'
    'DineMate · Restaurant Booking Assistant · '
    'Group 179 · Mock reservations only'
    '</div>',
    unsafe_allow_html=True
)
