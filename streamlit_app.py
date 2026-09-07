import os
import uuid
from datetime import datetime

import requests
import streamlit as st
from dotenv import load_dotenv


# ============================================================
# Environment / API configuration
# ============================================================
load_dotenv(override=True)

# Local development default.
# When deployed, set API_BASE_URL in your .env file or hosting environment.
API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
API_URL = f"{API_BASE_URL}/chat"
HEALTH_URL = f"{API_BASE_URL}/health"


# ============================================================
# Streamlit page configuration
# ============================================================
st.set_page_config(
    page_title="Aurora Hotel | AI Concierge",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# Styling
# ============================================================
st.markdown(
    """
    <style>
        :root {
            --aurora-bg: #07111f;
            --aurora-panel: rgba(15, 31, 52, 0.78);
            --aurora-panel-2: rgba(19, 39, 65, 0.72);
            --aurora-border: rgba(148, 178, 255, 0.16);
            --aurora-text: #eef4ff;
            --aurora-muted: #9eb0c9;
            --aurora-blue: #77b7ff;
            --aurora-cyan: #61e8ff;
            --aurora-green: #38d996;
            --aurora-danger: #ff6b81;
            --aurora-gold: #f5cf7a;
        }

        /* App background */
        .stApp {
            background:
                radial-gradient(circle at 18% 0%, rgba(65, 125, 255, 0.17), transparent 28%),
                radial-gradient(circle at 84% 8%, rgba(75, 223, 255, 0.10), transparent 24%),
                linear-gradient(180deg, #081321 0%, #07101c 55%, #050b13 100%);
            color: var(--aurora-text);
        }

        /* Main content width */
        .block-container {
            max-width: 1180px;
            padding-top: 1.4rem;
            padding-bottom: 2rem;
        }

        /* Sidebar */
        section[data-testid="stSidebar"] {
            background:
                linear-gradient(180deg, rgba(7, 18, 31, 0.98), rgba(9, 23, 39, 0.98));
            border-right: 1px solid var(--aurora-border);
        }

        section[data-testid="stSidebar"] .block-container {
            padding-top: 1.4rem;
        }

        /* Hide default header decoration */
        header[data-testid="stHeader"] {
            background: transparent;
        }

        /* Brand */
        .aurora-brand {
            display: flex;
            align-items: center;
            gap: 0.85rem;
            margin: 0.15rem 0 0.5rem 0;
        }

        .aurora-mark {
            width: 44px;
            height: 44px;
            border-radius: 14px;
            display: grid;
            place-items: center;
            font-size: 1.4rem;
            color: #07111f;
            background: linear-gradient(135deg, #e2f3ff 0%, #77b7ff 48%, #61e8ff 100%);
            box-shadow: 0 8px 24px rgba(72, 162, 255, 0.22);
        }

        .aurora-brand-title {
            font-size: 1.02rem;
            font-weight: 800;
            letter-spacing: 0.08em;
            color: #f7fbff;
            line-height: 1.1;
        }

        .aurora-brand-subtitle {
            margin-top: 0.18rem;
            font-size: 0.77rem;
            color: var(--aurora-muted);
        }

        /* Hero */
        .hero {
            position: relative;
            overflow: hidden;
            border: 1px solid var(--aurora-border);
            border-radius: 28px;
            padding: 2rem 2.1rem 1.8rem 2.1rem;
            margin-bottom: 1rem;
            background:
                radial-gradient(circle at 82% 0%, rgba(97, 232, 255, 0.14), transparent 33%),
                linear-gradient(135deg, rgba(19, 42, 70, 0.90), rgba(10, 26, 45, 0.82));
            box-shadow: 0 24px 70px rgba(0, 0, 0, 0.24);
        }

        .hero-kicker {
            color: var(--aurora-cyan);
            font-size: 0.74rem;
            font-weight: 800;
            letter-spacing: 0.18em;
            text-transform: uppercase;
            margin-bottom: 0.7rem;
        }

        .hero-title {
            color: #ffffff;
            font-size: clamp(2rem, 4vw, 3.2rem);
            font-weight: 850;
            line-height: 1.04;
            margin: 0;
            max-width: 760px;
        }

        .hero-title span {
            background: linear-gradient(90deg, #ffffff, #9fceff 55%, #61e8ff);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .hero-copy {
            max-width: 760px;
            margin-top: 0.8rem;
            color: #b9c8db;
            font-size: 1rem;
            line-height: 1.65;
        }

        /* Feature chips */
        .feature-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.55rem;
            margin-top: 1.1rem;
        }

        .feature-chip {
            border: 1px solid rgba(125, 180, 255, 0.20);
            background: rgba(7, 19, 33, 0.45);
            color: #cfe2f8;
            border-radius: 999px;
            padding: 0.48rem 0.72rem;
            font-size: 0.78rem;
        }

        /* Generic card */
        .glass-card {
            border: 1px solid var(--aurora-border);
            border-radius: 20px;
            padding: 1rem 1.05rem;
            background: linear-gradient(180deg, var(--aurora-panel), rgba(10, 24, 41, 0.66));
            box-shadow: 0 14px 38px rgba(0, 0, 0, 0.15);
        }

        .small-label {
            color: #7f94ae;
            font-size: 0.68rem;
            font-weight: 800;
            letter-spacing: 0.14em;
            text-transform: uppercase;
        }

        .status-online {
            color: var(--aurora-green);
            font-weight: 750;
        }

        .status-offline {
            color: var(--aurora-danger);
            font-weight: 750;
        }

        /* Sidebar dividers */
        .soft-divider {
            height: 1px;
            background: linear-gradient(90deg, transparent, rgba(148,178,255,.18), transparent);
            margin: 1rem 0;
        }

        /* Streamlit widgets */
        div[data-baseweb="select"] > div {
            background: rgba(14, 30, 50, 0.78) !important;
            border-color: rgba(148,178,255,.16) !important;
            border-radius: 12px !important;
        }

        .stButton > button {
            border-radius: 12px;
            border: 1px solid rgba(131, 181, 255, 0.18);
            background: rgba(15, 34, 57, 0.74);
            color: #e8f3ff;
            transition: all 0.18s ease;
        }

        .stButton > button:hover {
            border-color: rgba(97, 232, 255, 0.48);
            background: rgba(24, 52, 85, 0.92);
            color: #ffffff;
            transform: translateY(-1px);
        }

        /* Chat area */
        .chat-section-title {
            display: flex;
            justify-content: space-between;
            align-items: end;
            gap: 1rem;
            margin: 1.15rem 0 0.45rem 0;
        }

        .chat-section-title h3 {
            margin: 0;
            color: #f7fbff;
            font-size: 1.05rem;
        }

        .chat-section-title p {
            margin: 0.2rem 0 0 0;
            color: #8397af;
            font-size: 0.78rem;
        }

        div[data-testid="stChatMessage"] {
            border: 1px solid rgba(148, 178, 255, 0.11);
            border-radius: 18px;
            padding: 0.45rem 0.7rem;
            margin-bottom: 0.65rem;
            background: rgba(10, 25, 42, 0.58);
        }

        div[data-testid="stChatMessage"]:has(
            div[data-testid="stChatMessageAvatarUser"]
        ) {
            background: linear-gradient(
                135deg,
                rgba(35, 90, 148, 0.36),
                rgba(17, 45, 78, 0.50)
            );
            border-color: rgba(116, 184, 255, 0.20);
        }

        /* Chat input */
        div[data-testid="stChatInput"] {
            background: transparent;
        }

        div[data-testid="stChatInput"] textarea {
            border-radius: 16px !important;
        }

        /* Captions */
        .privacy-note {
            color: #72869f;
            font-size: 0.73rem;
            text-align: center;
            margin-top: 0.7rem;
        }


        /* ============================================================
           High-contrast readability fixes
           ============================================================ */

        /* General app text */
        .stApp,
        .stApp p,
        .stApp span,
        .stApp label,
        .stApp div {
            color: #eaf2ff;
        }

        /* Keep secondary/caption text readable */
        .stCaption,
        [data-testid="stCaptionContainer"],
        [data-testid="stCaptionContainer"] p {
            color: #9fb1c9 !important;
        }

        /* Sidebar section headings and labels */
        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3,
        section[data-testid="stSidebar"] h4,
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] p {
            color: #dce9f8 !important;
        }

        /* Selectbox selected text */
        div[data-baseweb="select"] span,
        div[data-baseweb="select"] div {
            color: #102033 !important;
        }

        /* Chat message text */
        div[data-testid="stChatMessage"] p,
        div[data-testid="stChatMessage"] li,
        div[data-testid="stChatMessage"] span,
        div[data-testid="stChatMessage"] strong,
        div[data-testid="stChatMessage"] em,
        div[data-testid="stChatMessage"] code {
            color: #f2f7ff !important;
            font-size: 1rem !important;
            line-height: 1.65 !important;
        }

        /* Assistant messages */
        div[data-testid="stChatMessage"]:has(
            div[data-testid="stChatMessageAvatarAssistant"]
        ) {
            background: rgba(13, 31, 51, 0.92) !important;
            border: 1px solid rgba(121, 177, 255, 0.22) !important;
        }

        /* User messages */
        div[data-testid="stChatMessage"]:has(
            div[data-testid="stChatMessageAvatarUser"]
        ) {
            background: linear-gradient(
                135deg,
                rgba(39, 99, 163, 0.78),
                rgba(27, 72, 121, 0.84)
            ) !important;
            border: 1px solid rgba(126, 196, 255, 0.32) !important;
        }

        /* Chat input outer area */
        div[data-testid="stChatInput"] {
            background: #0b1a2b !important;
            border-top: 1px solid rgba(148, 178, 255, 0.15);
            padding-top: 0.6rem;
        }

        /* Chat input box */
        div[data-testid="stChatInput"] > div {
            background: #f7f9fc !important;
            border: 1px solid #93b7df !important;
            border-radius: 16px !important;
        }

        div[data-testid="stChatInput"] textarea {
            background: #f7f9fc !important;
            color: #102033 !important;
            caret-color: #102033 !important;
            font-size: 1rem !important;
            font-weight: 500 !important;
        }

        div[data-testid="stChatInput"] textarea::placeholder {
            color: #657991 !important;
            opacity: 1 !important;
        }

        /* Chat send button */
        div[data-testid="stChatInput"] button {
            color: #18324e !important;
        }

        /* Markdown links inside chat */
        div[data-testid="stChatMessage"] a {
            color: #7ec8ff !important;
            text-decoration: underline;
        }

        /* Quick question and general buttons */
        .stButton > button,
        .stButton > button p,
        .stButton > button span {
            color: #f3f7ff !important;
        }

        /* Expander labels */
        details summary,
        details summary span {
            color: #dce8f7 !important;
        }

        /* Prevent Streamlit's theme from making hero custom text too dark */
        .hero .hero-title,
        .hero .hero-copy,
        .hero .hero-kicker,
        .hero .feature-chip,
        .aurora-brand-title,
        .aurora-brand-subtitle,
        .small-label,
        .status-online,
        .status-offline,
        .privacy-note,
        .chat-section-title h3,
        .chat-section-title p {
            opacity: 1 !important;
        }

        /* Mobile */
        @media (max-width: 760px) {
            .block-container {
                padding-left: 0.85rem;
                padding-right: 0.85rem;
            }

            .hero {
                padding: 1.4rem 1.25rem 1.25rem 1.25rem;
                border-radius: 22px;
            }

            .hero-copy {
                font-size: 0.92rem;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# Helpers
# ============================================================
@st.cache_data(ttl=10, show_spinner=False)
def check_api_health() -> bool:
    try:
        response = requests.get(HEALTH_URL, timeout=5)
        return response.status_code == 200
    except requests.RequestException:
        return False


def ask_aurora(question: str) -> str:
    """Send a user question plus guest context to the FastAPI backend."""
    payload = {
        "question": question,
        "session_id": st.session_state.session_id,
        "guest_type": st.session_state.guest_info["guest_type"],
        "loyalty": st.session_state.guest_info["loyalty"],
        "city": st.session_state.guest_info["city"],
    }

    try:
        response = requests.post(API_URL, json=payload, timeout=120)
        response.raise_for_status()

        data = response.json()
        answer = data.get("answer")

        if not answer:
            return (
                "I received a response from the server, but no answer was returned. "
                "Please try again."
            )

        return str(answer)

    except requests.Timeout:
        return (
            "The request took longer than expected. Please try again in a moment."
        )

    except requests.ConnectionError:
        return (
            "I cannot reach the Aurora API right now. Please make sure the FastAPI "
            "server is running and try again."
        )

    except requests.HTTPError as exc:
        status_code = exc.response.status_code if exc.response is not None else "unknown"
        return (
            f"The Aurora API returned an error (status {status_code}). "
            "Please try again."
        )

    except (requests.RequestException, ValueError):
        return (
            "Something went wrong while contacting Aurora. Please try again."
        )


def reset_conversation() -> None:
    """Start a fresh frontend and backend conversation session."""
    st.session_state.session_id = str(uuid.uuid4())
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Welcome to Aurora Hotel. I’m your AI concierge. "
                "How may I assist with your stay today?"
            ),
        }
    ]


# ============================================================
# Session state
# ============================================================
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Welcome to Aurora Hotel. I’m your AI concierge. "
                "How may I assist with your stay today?"
            ),
        }
    ]

if "guest_info" not in st.session_state:
    st.session_state.guest_info = {
        "guest_type": "Business",
        "loyalty": "Silver",
        "city": "New York",
    }


# ============================================================
# Sidebar
# ============================================================
with st.sidebar:
    st.markdown(
        """
        <div class="aurora-brand">
            <div class="aurora-mark">✦</div>
            <div>
                <div class="aurora-brand-title">AURORA HOTEL</div>
                <div class="aurora-brand-subtitle">AI Guest Concierge</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        "<div class='soft-divider'></div>",
        unsafe_allow_html=True,
    )

    api_online = check_api_health()
    status_class = "status-online" if api_online else "status-offline"
    status_text = "Concierge online" if api_online else "Concierge offline"
    status_dot = "●"

    st.markdown(
        f"""
        <div class="glass-card">
            <div class="small-label">Service status</div>
            <div class="{status_class}" style="margin-top:.35rem;">
                {status_dot} {status_text}
            </div>
            <div style="color:#8397af;font-size:.76rem;margin-top:.35rem;">
                {"Ready to answer your questions." if api_online
                 else "Start the FastAPI backend to begin chatting."}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("#### Personalise your stay")

    guest_types = ["Business", "Leisure", "Family", "Solo", "Couple", "Group", "VIP"]
    loyalty_tiers = ["Regular", "Bronze", "Silver", "Gold", "Platinum"]
    cities = [
        "New York",
        "Los Angeles",
        "Chicago",
        "Houston",
        "Sydney",
        "Melbourne",
        "Brisbane",
        "Perth",
    ]

    guest_type = st.selectbox(
        "Guest type",
        guest_types,
        index=guest_types.index(st.session_state.guest_info["guest_type"]),
    )

    loyalty = st.selectbox(
        "Loyalty tier",
        loyalty_tiers,
        index=loyalty_tiers.index(st.session_state.guest_info["loyalty"]),
    )

    city = st.selectbox(
        "City",
        cities,
        index=cities.index(st.session_state.guest_info["city"]),
    )

    st.session_state.guest_info = {
        "guest_type": guest_type,
        "loyalty": loyalty,
        "city": city,
    }

    st.markdown(
        "<div class='soft-divider'></div>",
        unsafe_allow_html=True,
    )

    if st.button("＋ Start new conversation", use_container_width=True):
        reset_conversation()
        st.rerun()

    with st.expander("Connection details"):
        st.caption(f"API: {API_BASE_URL}")
        st.caption(f"Session: {st.session_state.session_id[:8]}…")

    st.markdown(
        """
        <div style="color:#71849c;font-size:.72rem;line-height:1.55;margin-top:1rem;">
            Aurora uses retrieval-augmented generation (RAG) to answer questions
            using hotel information, policies and conversation context.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# Hero / page header
# ============================================================
st.markdown(
    """
    <div class="hero">
        <div class="hero-kicker">Aurora Intelligent Hospitality</div>
        <h1 class="hero-title">
            Your stay, made <span>effortless.</span>
        </h1>
        <div class="hero-copy">
            Ask Aurora about hotel policies, services, amenities and guest support.
            Your concierge uses your guest profile and hotel knowledge to provide
            relevant, personalised answers.
        </div>
        <div class="feature-row">
            <div class="feature-chip">✦ 24/7 AI concierge</div>
            <div class="feature-chip">⌁ Policy-aware answers</div>
            <div class="feature-chip">◎ Guest-aware support</div>
            <div class="feature-chip">↻ Conversation memory</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# Quick actions
# ============================================================
st.markdown(
    """
    <div class="chat-section-title">
        <div>
            <h3>Quick questions</h3>
            <p>Choose a common request or type your own message below.</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

quick_questions = [
    ("🕒", "Check-in & check-out", "What are the check-in and check-out times?"),
    ("🍽️", "Breakfast", "Is breakfast included and what time is it served?"),
    ("🛎️", "Hotel services", "What hotel services are available to guests?"),
    ("📋", "Policies", "Can you summarise the most important hotel policies?"),
]

cols = st.columns(4)

selected_quick_question = None

for col, (icon, label, question) in zip(cols, quick_questions):
    with col:
        if st.button(
            f"{icon} {label}",
            use_container_width=True,
            key=f"quick_{label}",
        ):
            selected_quick_question = question


# ============================================================
# Conversation
# ============================================================
st.markdown(
    f"""
    <div class="chat-section-title">
        <div>
            <h3>Aurora Concierge</h3>
            <p>
                {st.session_state.guest_info["guest_type"]} guest
                · {st.session_state.guest_info["loyalty"]} tier
                · {st.session_state.guest_info["city"]}
            </p>
        </div>
        <div style="color:#7890aa;font-size:.74rem;">
            {datetime.now().strftime("%d %b %Y")}
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# ============================================================
# User input
# ============================================================
typed_prompt = st.chat_input(
    "Ask about your stay, hotel services or policies…",
    disabled=not api_online,
)

prompt = selected_quick_question or typed_prompt

if prompt:
    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt,
        }
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Aurora is checking the hotel information…"):
            answer = ask_aurora(prompt)
        st.markdown(answer)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer,
        }
    )

    st.rerun()


# ============================================================
# Footer
# ============================================================
st.markdown(
    """
    <div class="privacy-note">
        Aurora AI Concierge · Responses are generated from the hotel's connected
        knowledge and may require staff confirmation for exceptional requests.
    </div>
    """,
    unsafe_allow_html=True,
)
