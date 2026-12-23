"""Premium Resume Matching Agent UI
Run: streamlit run app.py
"""

import streamlit as st
import pandas as pd

from llm import llm
from matching_agent import MatchingSession
from schemas import Requirements


# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="TalentIQ | Resume Matching",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

ss = st.session_state

if "session" not in ss:
    ss.session = MatchingSession()
    ss.chat = []
    ss.traces = []
    ss.started = False
    ss.pending = None


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown(
    """
    <style>
    /* Main application */
    .stApp {
        background: #0b1120;
        color: #e2e8f0;
    }

    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    header { visibility: hidden; }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: #111827;
        border-right: 1px solid #263247;
    }

    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: #f8fafc !important;
    }

    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] span {
        color: #e2e8f0;
    }

    /* Main title */
    .hero-title {
        font-size: 36px;
        font-weight: 800;
        color: #f8fafc;
        letter-spacing: -1px;
    }

    .hero-subtitle {
        color: #cbd5e1;
        font-size: 15px;
        margin-bottom: 25px;
    }

    /* Hero banner */
    .hero-card {
        background: linear-gradient(120deg, #172554, #312e81, #1e1b4b);
        border: 1px solid #4338ca;
        border-radius: 18px;
        padding: 25px;
        margin-bottom: 25px;
    }

    .hero-card h2 {
        color: #ffffff !important;
        font-size: 25px;
        margin-bottom: 8px;
    }

    .hero-card p {
        color: #e0e7ff !important;
    }

    .status-badge {
        display: inline-block;
        background: #064e3b;
        color: #a7f3d0 !important;
        padding: 5px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
    }

    /* Metric cards */
    .metric-card {
        background: #151f32;
        border: 1px solid #334155;
        border-radius: 14px;
        padding: 20px;
        min-height: 110px;
    }

    .metric-label {
        color: #cbd5e1 !important;
        font-size: 13px;
    }

    .metric-value {
        font-size: 27px;
        font-weight: 800;
        color: #ffffff !important;
        margin-top: 8px;
    }

    .section-heading {
        color: #f8fafc !important;
        font-size: 19px;
        font-weight: 700;
        margin-top: 25px;
        margin-bottom: 12px;
    }

    /* Buttons */
    .stButton button {
        border-radius: 10px;
        border: 1px solid #475569;
        background: #1e293b;
        color: #f1f5f9 !important;
        transition: all 0.2s ease;
    }

    .stButton button:hover {
        border-color: #818cf8;
        color: #ffffff !important;
    }

    .stButton button[kind="primary"] {
        background: linear-gradient(90deg, #4f46e5, #7c3aed);
        border: none;
        color: #ffffff !important;
    }

    /* Text inputs */
    .stTextArea textarea,
    .stChatInput textarea,
    .stTextInput input {
        background: #172033 !important;
        color: #f8fafc !important;
        border: 1px solid #475569 !important;
        border-radius: 12px !important;
        caret-color: #ffffff;
    }

    .stTextArea textarea::placeholder,
    .stChatInput textarea::placeholder {
        color: #94a3b8 !important;
    }

    /* Chat message cards */
    div[data-testid="stChatMessage"] {
        background: #172338 !important;
        border: 1px solid #334155 !important;
        border-radius: 16px !important;
        padding: 20px !important;
        margin-bottom: 16px !important;
    }

    /* Chat message text */
    div[data-testid="stChatMessage"] p,
    div[data-testid="stChatMessage"] li,
    div[data-testid="stChatMessage"] label,
    div[data-testid="stChatMessage"] strong,
    div[data-testid="stChatMessage"] em,
    div[data-testid="stChatMessage"] blockquote {
        color: #e2e8f0 !important;
    }

    /* Chat headings */
    div[data-testid="stChatMessage"] h1,
    div[data-testid="stChatMessage"] h2,
    div[data-testid="stChatMessage"] h3,
    div[data-testid="stChatMessage"] h4 {
        color: #ffffff !important;
        font-weight: 750 !important;
    }

    div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {
        color: #e2e8f0 !important;
    }

    /* Chat tables */
    div[data-testid="stChatMessage"] table {
        color: #f1f5f9 !important;
        border-collapse: collapse !important;
        width: 100% !important;
    }

    div[data-testid="stChatMessage"] th {
        background: #263650 !important;
        color: #ffffff !important;
        border: 1px solid #64748b !important;
        padding: 9px !important;
    }

    div[data-testid="stChatMessage"] td {
        background: #172338 !important;
        color: #f1f5f9 !important;
        border: 1px solid #475569 !important;
        padding: 9px !important;
    }

    /* Inline and fenced code */
    div[data-testid="stChatMessage"] code {
        background: #293b55 !important;
        color: #c7d2fe !important;
        border-radius: 5px;
        padding: 3px 6px;
    }

    div[data-testid="stChatMessage"] pre {
        background: #0b1220 !important;
        border: 1px solid #334155 !important;
        border-radius: 10px !important;
        padding: 12px !important;
    }

    div[data-testid="stChatMessage"] pre code {
        color: #e2e8f0 !important;
        background: transparent !important;
    }

    div[data-testid="stChatMessage"] a {
        color: #a5b4fc !important;
    }

    div[data-testid="stChatMessage"] hr {
        border-color: #475569 !important;
    }

    /* Expanders */
    div[data-testid="stExpander"] {
        background: #172338 !important;
        border: 1px solid #334155 !important;
        border-radius: 12px !important;
    }

    div[data-testid="stExpander"] summary,
    div[data-testid="stExpander"] summary p {
        color: #f8fafc !important;
    }

    /* Dataframe container */
    div[data-testid="stDataFrame"] {
        border: 1px solid #334155;
        border-radius: 12px;
        overflow: hidden;
    }

    /* General text contrast */
    .stApp p,
    .stApp li,
    .stApp label {
        color: #e2e8f0;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# DATA AND SESSION HELPERS
# --------------------------------------------------

SAMPLES = [
    "Compare the top 3 matches side by side",
    "Why did #1 rank higher than #2?",
    "Make Kubernetes a must-have",
    "Drop the years requirement",
    "Deep analysis of the top 10",
    "Final recommendation",
    "Interview questions for #1",
]


def reset_session():
    for key in ("session", "chat", "traces", "started", "pending"):
        ss.pop(key, None)
    st.rerun()


def send_message(message: str):
    """Send a message to the existing matching agent and store its response."""
    with st.spinner("🧠 AI Agent is analyzing candidates..."):
        if ss.started:
            turn = ss.session.send(message)
        else:
            turn = ss.session.start(message)

    ss.started = True
    ss.chat.extend(
        [
            ("user", message),
            ("assistant", turn.reply),
        ]
    )
    ss.traces.append(turn.trace)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:
    st.markdown(
        """
        <div style="padding:10px 0 20px 0">
            <div style="font-size:28px;font-weight:800;color:#a5b4fc">
                🧭 TalentIQ
            </div>
            <div style="color:#cbd5e1;font-size:12px">
                INTELLIGENT TALENT DISCOVERY
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()
    st.markdown("### ⚙️ Agent Configuration")
    st.caption(f"AI Engine: {llm.label}")

    if not ss.started:
        st.markdown("### 📄 Job Requirements")

        jd = st.text_area(
            "Job description",
            height=220,
            placeholder=(
                "Example:\n\n"
                "Looking for a Senior React Developer with 3+ years "
                "experience.\n\n"
                "Required skills:\n"
                "- React\n"
                "- JavaScript\n"
                "- TypeScript\n"
                "- REST APIs"
            ),
            label_visibility="collapsed",
        )

        if st.button(
            "🚀 Start Matching",
            type="primary",
            use_container_width=True,
            disabled=not jd.strip(),
        ):
            ss.pending = jd.strip()
            st.rerun()

        st.markdown("### ✨ Quick Start")

        if st.button(
            "📂 Load Sample Job Description",
            use_container_width=True,
        ):
            ss.pending = "@data/jd_senior_react.txt"
            st.rerun()

    else:
        st.markdown("### ⚡ Quick Actions")

        for index, prompt in enumerate(SAMPLES):
            if st.button(
                prompt,
                key=f"sample_{index}",
                use_container_width=True,
            ):
                ss.pending = prompt
                st.rerun()

        st.divider()

        state = ss.session.state
        requirements = state.get("requirements")

        if requirements:
            st.markdown("### 📋 Requirements")

            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">CURRENT ROUND</div>
                    <div class="metric-value">
                        {state.get('round', '-')}
                    </div>
                    <br>
                    <div class="metric-label">REQUIREMENTS VERSION</div>
                    <div style="color:#c7d2fe;font-size:20px">
                        v{requirements['version']}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            with st.expander("View current requirements"):
                st.markdown(Requirements(**requirements).summary())

        st.divider()

        if st.button("🔄 Reset Session", use_container_width=True):
            reset_session()


# --------------------------------------------------
# PROCESS PENDING MESSAGE
# --------------------------------------------------

if ss.pending:
    pending_message = ss.pending
    ss.pending = None
    send_message(pending_message)
    st.rerun()


# --------------------------------------------------
# MAIN DASHBOARD HEADER
# --------------------------------------------------

st.markdown(
    '<div class="hero-title">Talent Matching Dashboard</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero-subtitle">
        AI-powered resume screening, candidate ranking and
        intelligent recruitment insights.
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero-card">
        <h2>🎯 Find Your Perfect Candidate</h2>
        <p>
            Let AI analyze your job requirements, evaluate resumes,
            identify top talent and explain why candidates match.
        </p>
        <span class="status-badge">● AI MATCHING ENGINE</span>
    </div>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# DASHBOARD METRICS
# --------------------------------------------------

state = ss.session.state
shortlist = state.get("shortlist") or []

if ss.started:
    columns = st.columns(4)

    metrics = [
        ("👥", "SHORTLISTED", len(shortlist)),
        ("💬", "CONVERSATIONS", len(ss.chat)),
        ("🔄", "CURRENT ROUND", state.get("round", 0)),
        (
            "📋",
            "REQUIREMENTS",
            state.get("requirements", {}).get("version", 0),
        ),
    ]

    for column, (icon, label, value) in zip(columns, metrics):
        with column:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">{icon} {label}</div>
                    <div class="metric-value">{value}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


# --------------------------------------------------
# CHAT INTERFACE
# --------------------------------------------------

st.markdown(
    '<div class="section-heading">💬 AI Conversation</div>',
    unsafe_allow_html=True,
)

if not ss.started:
    st.info(
        "👈 Enter a job description in the sidebar "
        "to start finding matching candidates."
    )

    st.markdown(
        """
        ### What you can do with TalentIQ

        - 🔎 Discover candidates matching your job description.
        - 📊 Compare candidate rankings.
        - 🧠 Understand why candidates received their scores.
        - ⚙️ Refine mandatory and optional requirements.
        - 🎤 Generate interview questions.
        - 🏆 Get a final hiring recommendation.
        """
    )

else:
    assistant_trace_index = 0

    for role, content in ss.chat:
        with st.chat_message(
            role,
            avatar="👤" if role == "user" else "🧭",
        ):
            st.markdown(content)

            if role == "assistant":
                with st.expander("🔍 View Agent Execution Trace"):
                    if assistant_trace_index < len(ss.traces):
                        trace = ss.traces[assistant_trace_index]
                        st.code(
                            "\n".join(trace) if trace else "No steps recorded",
                            language="text",
                        )
                    else:
                        st.caption("No trace available for this response.")

                assistant_trace_index += 1


# --------------------------------------------------
# CANDIDATE SHORTLIST
# --------------------------------------------------

if shortlist:
    st.divider()

    st.markdown(
        '<div class="section-heading">🏆 Candidate Leaderboard</div>',
        unsafe_allow_html=True,
    )

    candidate_data = [
        {
            "Rank": index + 1,
            "Candidate": candidate["name"],
            "Candidate ID": candidate["candidate_id"],
            "Match Score": candidate["total"],
            "Experience (Years)": candidate["years_total"],
        }
        for index, candidate in enumerate(shortlist)
    ]

    candidate_df = pd.DataFrame(candidate_data)

    st.dataframe(
        candidate_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Match Score": st.column_config.ProgressColumn(
                "Match Score",
                format="%.2f",
                min_value=0,
                max_value=100,
            )
        },
    )

    st.markdown("### 📈 Candidate Match Scores")

    if not candidate_df.empty:
        score_chart = candidate_df.set_index("Candidate")["Match Score"]
        st.bar_chart(score_chart)


# --------------------------------------------------
# CHAT INPUT
# --------------------------------------------------

if ss.started:
    message = st.chat_input(
        "Ask TalentIQ anything about your candidates..."
    )

    if message:
        ss.pending = message
        st.rerun()
