import os
import html
import streamlit as st
from dotenv import load_dotenv
from agent import fetch_news_feed, ask_research_agent
from auth import (
    init_db,
    register_user,
    authenticate_user,
    get_current_user,
    logout_user,
    mark_google_login_pending,
)

load_dotenv()
init_db()

st.set_page_config(
    page_title="PulseAI — Live AI News, Learn & Jobs",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def get_api_key() -> str:
    try:
        if "GEMINI_API_KEY" in st.secrets:
            return st.secrets["GEMINI_API_KEY"].strip()
    except Exception:
        pass
    return os.getenv("GEMINI_API_KEY", "").strip()


# --- Custom Dark Portal CSS ---
st.markdown("""
<style>
    [data-testid="stAppViewContainer"] {
        scroll-behavior: smooth;
    }
    .stApp {
        background-color: #08090e;
        color: #f3f4f6;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        overflow-x: hidden;
    }
    #MainMenu, footer, header {visibility: hidden;}

    /* Full-screen desktop fit */
    .block-container {
        padding-top: 1.2rem;
        padding-bottom: 3rem;
        padding-left: 3rem !important;
        padding-right: 3rem !important;
        max-width: 100% !important;
    }

    .brand {
        font-size: 1.7rem;
        font-weight: 900;
        background: linear-gradient(90deg, #a855f7, #38bdf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: -0.5px;
        line-height: 2.2rem;
    }
    .nav-divider {
        border-bottom: 1px solid #1a1d2d;
        margin: 0.5rem 0 1.8rem 0;
    }
    .badge {
        display: inline-block;
        background: #141726;
        border: 1px solid #262b42;
        color: #a78bfa;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.08em;
        padding: 0.35rem 0.85rem;
        border-radius: 999px;
        margin-bottom: 1rem;
    }
    .hero-title {
        font-size: clamp(2.1rem, 4vw, 3.4rem);
        font-weight: 800;
        line-height: 1.08;
        letter-spacing: -1.5px;
        margin-bottom: 1rem;
        color: #ffffff;
    }
    .hero-title span { color: #a855f7; }
    .hero-sub {
        font-size: 1.05rem;
        color: #9ca3af;
        line-height: 1.6;
        max-width: 620px;
        margin-bottom: 1.5rem;
    }
    .briefing-box {
        background: linear-gradient(145deg, #121524, #0e101c);
        border: 1px solid #262b45;
        border-left: 4px solid #8b5cf6;
        border-radius: 14px;
        padding: 1.25rem 1.5rem;
        margin: 1rem 0 2rem 0;
    }
    .briefing-label {
        font-size: 0.75rem;
        font-weight: 700;
        color: #38bdf8;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin-bottom: 0.4rem;
    }
    .section-kicker {
        font-size: 0.75rem;
        font-weight: 700;
        color: #2dd4bf;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        margin-bottom: 0.25rem;
    }
    .section-title {
        font-size: clamp(1.4rem, 2.5vw, 1.85rem);
        font-weight: 800;
        color: #ffffff;
        margin-bottom: 1.25rem;
        letter-spacing: -0.5px;
    }
    .portal-card, .news-card {
        background: #111420;
        border: 1px solid #1e2235;
        border-radius: 16px;
        overflow: hidden;
        transition: transform 0.2s ease, border-color 0.2s ease;
        margin-bottom: 1.2rem;
    }
    .portal-card { padding: 1.35rem; }
    .portal-card:hover, .news-card:hover {
        transform: translateY(-3px);
        border-color: #7c3aed;
    }
    .card-img { width: 100%; height: 200px; object-fit: cover; border-bottom: 1px solid #1e2235; }
    .card-img-large { width: 100%; height: 340px; object-fit: cover; border-bottom: 1px solid #1e2235; }
    .card-body { padding: 1.15rem 1.25rem; }
    .cat-pill {
        display: inline-block;
        font-size: 0.68rem;
        font-weight: 700;
        letter-spacing: 0.06em;
        padding: 0.2rem 0.6rem;
        border-radius: 6px;
        background: #1d2238;
        color: #38bdf8;
        margin-right: 0.5rem;
    }
    .card-meta { font-size: 0.78rem; color: #6b7280; margin-bottom: 0.6rem; }
    .card-title { font-size: 1.08rem; font-weight: 700; color: #f9fafb; line-height: 1.35; text-decoration: none; display: block; margin-bottom: 0.5rem; }
    .card-title-large { font-size: 1.5rem; font-weight: 800; color: #ffffff; line-height: 1.25; text-decoration: none; display: block; margin-bottom: 0.6rem; }
    .card-desc { font-size: 0.88rem; color: #9ca3af; line-height: 1.5; margin-bottom: 1rem; }
    .card-footer {
        display: flex;
        justify-content: space-between;
        font-size: 0.8rem;
        color: #9ca3af;
        border-top: 1px solid #1a1e30;
        padding-top: 0.75rem;
    }
    .card-footer a { color: #a855f7; text-decoration: none; font-weight: 600; }

    /* Unified Button Styling (Primary & Secondary) */
    div.stButton > button[kind="secondary"],
    div.stFormSubmitButton > button[kind="secondary"] {
        background-color: #131624;
        color: #e5e7eb;
        border: 1px solid #242940;
        border-radius: 999px;
        padding: 0.4rem 0.9rem;
        font-size: 0.85rem;
        font-weight: 600;
        white-space: nowrap;
    }
    div.stButton > button[kind="secondary"]:hover,
    div.stFormSubmitButton > button[kind="secondary"]:hover {
        border-color: #8b5cf6;
        color: #ffffff;
        background-color: #1c2036;
    }
    div.stButton > button[kind="primary"],
    div.stFormSubmitButton > button[kind="primary"] {
        background: linear-gradient(90deg, #7c3aed, #9333ea) !important;
        border: none !important;
        border-radius: 999px;
        padding: 0.4rem 0.9rem;
        font-size: 0.85rem;
        font-weight: 600;
        color: #ffffff !important;
        white-space: nowrap;
    }

    /* Footer Link Buttons (Tertiary) */
    div.stButton > button[kind="tertiary"] {
        background: transparent !important;
        border: none !important;
        color: #9ca3af !important;
        padding: 0.15rem 0 !important;
        min-height: 0 !important;
        font-size: 0.88rem !important;
        font-weight: 400 !important;
        justify-content: flex-start !important;
        text-align: left !important;
    }
    div.stButton > button[kind="tertiary"]:hover {
        color: #ffffff !important;
        background: transparent !important;
    }

    /* ==========================================
       MOBILE RESPONSIVE RULES (Phones & Tablets)
       ========================================== */
    @media (max-width: 768px) {
        .block-container {
            padding-top: 0.75rem !important;
            padding-left: 1rem !important;
            padding-right: 1rem !important;
        }
        [data-testid="stHorizontalBlock"] {
            flex-wrap: wrap !important;
            gap: 0.45rem !important;
        }
        [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
            min-width: calc(50% - 0.45rem) !important;
            flex: 1 1 calc(50% - 0.45rem) !important;
        }
        .brand {
            font-size: 1.5rem;
            text-align: left;
        }
        .hero-title {
            letter-spacing: -0.8px;
        }
        .hero-sub {
            font-size: 0.95rem;
        }
        .card-img, .card-img-large {
            height: 190px;
        }
        .card-title-large {
            font-size: 1.2rem;
        }
        .briefing-box {
            padding: 1rem;
        }
    }

    /* ==========================================
       MULTI-COLUMN FOOTER
       ========================================== */
    .footer-top-divider {
        margin-top: 5rem;
        margin-bottom: 2.5rem;
        border-top: 1px solid #1a1d2d;
    }
    .footer-brand-desc {
        margin: 0.75rem 0 1.4rem 0;
        line-height: 1.6;
        color: #9ca3af;
        font-size: 0.88rem;
        max-width: 280px;
    }
    .footer-social-label {
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.09em;
        color: #9ca3af;
        text-transform: uppercase;
        margin-bottom: 0.75rem;
    }
    .social-row {
        display: flex;
        gap: 0.45rem;
        flex-wrap: wrap;
        margin-bottom: 1.25rem;
    }
    .social-btn {
        width: 34px;
        height: 34px;
        border-radius: 8px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        text-decoration: none;
        font-weight: 700;
        font-size: 0.85rem;
        color: #ffffff !important;
        transition: transform 0.15s ease, opacity 0.15s ease;
    }
    .social-btn:hover { transform: translateY(-2px); opacity: 0.9; }
    .soc-x { background: #ffffff; color: #000000 !important; }
    .soc-in { background: #0a66c2; }
    .soc-gh { background: #24292e; border: 1px solid #3b4252; }
    .soc-yt { background: #ff0000; }
    .soc-mail { background: #8b5cf6; }

    .powered-pill {
        display: inline-block;
        background: #000000;
        border: 1px solid #23273a;
        color: #ffffff;
        font-weight: 800;
        font-size: 0.85rem;
        padding: 0.35rem 0.75rem;
        border-radius: 8px;
        margin-bottom: 0.4rem;
    }
    .footer-col-title {
        color: #ffffff;
        font-weight: 700;
        font-size: 0.92rem;
        margin-bottom: 0.85rem;
    }
    .footer-links {
        list-style: none;
        padding: 0;
        margin: 0;
        display: flex;
        flex-direction: column;
        gap: 0.65rem;
    }
    .footer-links a {
        color: #9ca3af;
        text-decoration: none;
        font-size: 0.88rem;
        transition: color 0.15s ease;
    }
    .footer-links a:hover {
        color: #ffffff;
    }
    .footer-bottom {
        margin-top: 2.5rem;
        padding-top: 1.25rem;
        border-top: 1px solid #161926;
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 0.8rem;
        color: #6b7280;
    }
</style>
""", unsafe_allow_html=True)

# --- Session State Initialization ---
if "page" not in st.session_state:
    st.session_state.page = "News"
if "selected_topic" not in st.session_state:
    st.session_state.selected_topic = "All topic hubs"
if "feed_data" not in st.session_state:
    st.session_state.feed_data = None
if "last_loaded_topic" not in st.session_state:
    st.session_state.last_loaded_topic = None
if "pulse_chat" not in st.session_state:
    st.session_state.pulse_chat = []

api_key = get_api_key()
current_user = get_current_user()

PROTECTED_PAGES = {"Learn", "Jobs", "Ask Pulse"}


def go_to(page_name: str):
    st.session_state.page = page_name
    st.rerun()


@st.dialog("Welcome to PulseAI")
def show_auth_dialog(message: str = "Sign in or create a free account to continue."):
    st.caption(message)

    if st.button("🔵 Continue with Google", key="modal_google_btn", type="primary", use_container_width=True):
        try:
            mark_google_login_pending()
            st.login("google")
        except Exception:
            st.info("Add your Google OAuth credentials to `.streamlit/secrets.toml` to enable Google login.")

    st.markdown("<div style='text-align:center; color:#6b7280; margin: 0.75rem 0;'>— or continue with email —</div>", unsafe_allow_html=True)

    tab_signin, tab_signup = st.tabs(["Sign In", "Sign Up Free"])

    with tab_signin:
        with st.form("modal_signin_form"):
            email = st.text_input("Email", placeholder="you@example.com")
            password = st.text_input("Password", type="password")
            if st.form_submit_button("Sign In", type="primary", use_container_width=True):
                ok, result = authenticate_user(email, password)
                if ok:
                    st.session_state["session_active"] = True
                    st.session_state["auth_user"] = result
                    if "pending_page" in st.session_state:
                        st.session_state.page = st.session_state.pop("pending_page")
                    st.rerun()
                else:
                    st.error(result)

    with tab_signup:
        with st.form("modal_signup_form"):
            name = st.text_input("Full Name", placeholder="Gagan M R")
            new_email = st.text_input("Email", placeholder="you@example.com")
            new_password = st.text_input("Password (min 6 chars)", type="password")
            if st.form_submit_button("Create Free Account", type="primary", use_container_width=True):
                ok, msg = register_user(name, new_email, new_password)
                if ok:
                    st.session_state["session_active"] = True
                    st.session_state["auth_user"] = {
                        "name": name.strip(),
                        "email": new_email.strip().lower(),
                        "provider": "email",
                    }
                    if "pending_page" in st.session_state:
                        st.session_state.page = st.session_state.pop("pending_page")
                    st.rerun()
                else:
                    st.error(msg)


def navigate_to(page_name: str):
    """Shared navigation handler for both Navbar and Footer."""
    if page_name in PROTECTED_PAGES and not current_user:
        st.session_state.pending_page = page_name
        show_auth_dialog(f"Sign in to access the **{page_name}** page.")
    else:
        go_to(page_name)


# ==========================================
# TOP ANCHOR & NAVIGATION BAR
# ==========================================
st.markdown('<div id="top"></div>', unsafe_allow_html=True)

nav_cols = st.columns([1.4, 0.9, 0.9, 0.9, 1.0, 1.4, 1.1, 1.2])

with nav_cols[0]:
    st.markdown('<div class="brand">PulseAI</div>', unsafe_allow_html=True)

nav_items = [("Learn", 1), ("News", 2), ("Jobs", 3), ("Mission", 4)]
for label, col_idx in nav_items:
    with nav_cols[col_idx]:
        is_active = st.session_state.page == label
        if st.button(label, key=f"nav_{label}", type="primary" if is_active else "secondary", use_container_width=True):
            navigate_to(label)

with nav_cols[5]:
    if st.button("⚡ Ask Pulse", key="nav_pulse", type="primary" if st.session_state.page == "Ask Pulse" else "secondary", use_container_width=True):
        navigate_to("Ask Pulse")

if current_user:
    with nav_cols[6]:
        st.markdown(f"<div style='padding-top:6px; font-size:0.85rem; color:#38bdf8; text-align:right;'>👤 {html.escape(current_user['name'].split()[0])}</div>", unsafe_allow_html=True)
    with nav_cols[7]:
        if st.button("Log out", key="nav_logout", use_container_width=True):
            logout_user()
            st.session_state.page = "News"
            st.rerun()
else:
    with nav_cols[6]:
        if st.button("Sign In", key="nav_signin", use_container_width=True):
            show_auth_dialog()
    with nav_cols[7]:
        if st.button("Sign up free", key="nav_signup", type="primary", use_container_width=True):
            show_auth_dialog("Create your free PulseAI account.")

st.markdown('<div class="nav-divider"></div>', unsafe_allow_html=True)

# Extra safety guard: redirect back to News if a logged-out user lands on a protected page
if st.session_state.page in PROTECTED_PAGES and not current_user:
    st.session_state.page = "News"


# ==========================================
# HELPER: RENDER NEWS CARD
# ==========================================
def render_card(story: dict, large: bool = False):
    img_class = "card-img-large" if large else "card-img"
    title_class = "card-title-large" if large else "card-title"
    title = html.escape(story["title"])
    desc = html.escape(story["body"][:190] + ("..." if len(story["body"]) > 190 else ""))
    source = html.escape(story["source"])
    date = html.escape(story["date"])
    cat = html.escape(story["category"])
    url = story["url"]
    img = story["image"]

    st.markdown(f"""
    <div class="news-card">
        <img src="{img}" class="{img_class}" onerror="this.src='https://images.unsplash.com/photo-1677442136019-21780ecad995?w=800&q=80'"/>
        <div class="card-body">
            <div class="card-meta"><span class="cat-pill">{cat}</span> {date}</div>
            <a href="{url}" target="_blank" class="{title_class}">{title}</a>
            <div class="card-desc">{desc}</div>
            <div class="card-footer">
                <span>{source}</span>
                <a href="{url}" target="_blank">Read story →</a>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# PAGE 1: NEWS (Default Home)
# ==========================================
if st.session_state.page == "News":
    hero_col1, hero_col2 = st.columns([1.35, 1], gap="large")
    with hero_col1:
        st.markdown('<div class="badge">● UPDATED LIVE • AGENTIC AI CURATED</div>', unsafe_allow_html=True)
        st.markdown('<div class="hero-title">AI News. <span>Without<br>the noise.</span></div>', unsafe_allow_html=True)
        st.markdown('<div class="hero-sub">Source-checked AI coverage of product launches, policy shifts, security alerts, and industry moves—researched live by your AI agent.</div>', unsafe_allow_html=True)

    with hero_col2:
        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
        if current_user:
            with st.form("custom_search_form", border=False):
                custom_query = st.text_input(
                    "Search",
                    placeholder="Search e.g. 'India AI startups', 'Nvidia', 'AI security'...",
                    label_visibility="collapsed",
                )
                if st.form_submit_button("Research Topic →", type="primary", use_container_width=True) and custom_query.strip():
                    st.session_state.selected_topic = custom_query.strip()
        else:
            if st.button("🔍 Search any AI topic... (Sign in to search)", key="locked_search_box", use_container_width=True):
                show_auth_dialog("Sign in or create a free account to search custom AI topics.")

    TOPICS = ["All topic hubs", "OpenAI", "Anthropic", "Google AI", "Meta AI", "Nvidia", "Policy", "India Tech"]
    pill_cols = st.columns(len(TOPICS))
    for idx, t in enumerate(TOPICS):
        is_active = st.session_state.selected_topic == t
        if pill_cols[idx].button(t, key=f"pill_{t}", type="primary" if is_active else "secondary", use_container_width=True):
            st.session_state.selected_topic = t
            st.rerun()

    if not api_key or api_key == "your_gemini_api_key_here":
        st.error("⚠️ `GEMINI_API_KEY` is missing. Add it to your `.env` file or Streamlit Secrets.")
        st.stop()

    if st.session_state.last_loaded_topic != st.session_state.selected_topic:
        with st.spinner(f"Agent is fetching live stories for '{st.session_state.selected_topic}'..."):
            try:
                st.session_state.feed_data = fetch_news_feed(st.session_state.selected_topic, api_key)
                st.session_state.last_loaded_topic = st.session_state.selected_topic
            except Exception as e:
                st.error(f"Could not fetch news right now: {e}")
                st.stop()

    feed = st.session_state.feed_data
    stories = feed.get("stories", [])

    st.markdown(f"""
    <div class="briefing-box">
        <div class="briefing-label">⚡ Today's Agent Briefing — {html.escape(st.session_state.selected_topic)}</div>
        <div style="color: #e5e7eb; font-size: 0.98rem; line-height: 1.6;">{html.escape(feed.get("briefing", ""))}</div>
    </div>
    """, unsafe_allow_html=True)

    if stories:
        st.markdown('<div class="section-kicker">● LATEST SIGNAL</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-title">What matters right now</div>', unsafe_allow_html=True)
        bento_left, bento_right = st.columns([1.35, 1], gap="medium")
        with bento_left:
            render_card(stories[0], large=True)
        with bento_right:
            if len(stories) > 1: render_card(stories[1])
            if len(stories) > 2: render_card(stories[2])

    if len(stories) > 3:
        st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)
        st.markdown('<div class="section-title">More stories</div>', unsafe_allow_html=True)
        remaining = stories[3:]
        for i in range(0, len(remaining), 3):
            cols = st.columns(3, gap="medium")
            for j, story in enumerate(remaining[i:i + 3]):
                with cols[j]:
                    render_card(story)


# ==========================================
# PAGE 2: LEARN
# ==========================================
elif st.session_state.page == "Learn":
    st.markdown('<div class="badge">FREE AI EDUCATION</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-title">Learn AI. <span>From zero<br>to building agents.</span></div>', unsafe_allow_html=True)

    courses = [
        ("Beginner", "What is Generative AI & LLMs?", "Understand transformers, tokens, embeddings, and how models like Gemini work under the hood."),
        ("Intermediate", "Agentic AI & Tool Calling", "Build autonomous Python agents that search the web, call APIs, and verify facts."),
        ("Practical", "Prompt Engineering Mastery", "Learn structured JSON outputs, system instructions, and evaluation rubrics."),
    ]
    cols = st.columns(3, gap="medium")
    for col, (level, title, desc) in zip(cols, courses):
        with col:
            st.markdown(f"""
            <div class="portal-card">
                <div class="card-meta"><span class="cat-pill">{level}</span> Free Guide</div>
                <div class="card-title">{title}</div>
                <div class="card-desc">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('<div class="section-title" style="margin-top:1.5rem;">Generate a Custom Study Guide</div>', unsafe_allow_html=True)
    with st.form("learn_form"):
        learn_topic = st.text_input("What AI concept do you want to learn?", placeholder="e.g., RAG vs Fine-Tuning, LangGraph, Vector Databases")
        if st.form_submit_button("Generate Guide →", type="primary") and learn_topic.strip():
            with st.spinner("PulseAI is writing your study guide..."):
                guide = ask_research_agent(f"Write a beginner-friendly, structured study guide with key takeaways for: {learn_topic}", api_key)
                st.markdown(guide)


# ==========================================
# PAGE 3: JOBS
# ==========================================
elif st.session_state.page == "Jobs":
    st.markdown('<div class="badge">AI CAREERS</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Live AI & ML Job Search</div>', unsafe_allow_html=True)

    with st.form("job_search_form"):
        j_col1, j_col2 = st.columns([3, 1])
        with j_col1:
            job_query = st.text_input("Role & Location", value="Entry level AI ML Engineer Bengaluru", label_visibility="collapsed")
        with j_col2:
            find_jobs = st.form_submit_button("Search Live Jobs →", type="primary", use_container_width=True)

    if find_jobs and job_query.strip():
        with st.spinner("Agent is searching for recent job postings..."):
            res = ask_research_agent(f"Find recent job openings and hiring companies for: {job_query}. List them clearly with links.", api_key)
            st.markdown(res)
    else:
        st.markdown("<div style='min-height: 28vh;'></div>", unsafe_allow_html=True)


# ==========================================
# PAGE 4: MISSION
# ==========================================
elif st.session_state.page == "Mission":
    st.markdown('<div class="badge">INDEPENDENT • OPEN • FOR EVERYONE</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-title">Clear AI signal.<br><span>Zero hype.</span></div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="portal-card">
        <div class="card-title">Why we built PulseAI</div>
        <div class="card-desc" style="font-size: 1rem;">
            AI moves faster than any single person can track. PulseAI combines <b>Agentic AI</b> (autonomous live web & news search)
            with <b>Generative AI</b> (structured synthesis) to deliver verified stories, practical learning guides, and real-time research—completely free and open-source.
        </div>
    </div>
    <div style="min-height: 18vh;"></div>
    """, unsafe_allow_html=True)


# ==========================================
# PAGE 5: ASK PULSE (AI Chat Agent — Footer Stays Below)
# ==========================================
elif st.session_state.page == "Ask Pulse":
    st.markdown('<div class="badge">LIVE WEB-CONNECTED AI TUTOR</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">⚡ Ask Pulse Anything</div>', unsafe_allow_html=True)

    chat_box = st.container(height=420, border=True)
    with chat_box:
        if not st.session_state.pulse_chat:
            st.markdown(
                "<div style='color:#6b7280; text-align:center; padding-top:150px; font-size:0.95rem;'>"
                "Ask anything about today's AI news, papers, or concepts. PulseAI will search the live web for you."
                "</div>",
                unsafe_allow_html=True,
            )
        for msg in st.session_state.pulse_chat:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    with st.form("pulse_chat_form", clear_on_submit=True):
        c_col1, c_col2 = st.columns([5, 1])
        with c_col1:
            prompt = st.text_input(
                "Ask Pulse",
                placeholder="Ask about any AI news, paper, or concept...",
                label_visibility="collapsed",
            )
        with c_col2:
            send_clicked = st.form_submit_button("Send →", type="primary", use_container_width=True)

    if send_clicked and prompt.strip():
        st.session_state.pulse_chat.append({"role": "user", "content": prompt.strip()})
        with st.spinner("PulseAI is searching the live web..."):
            reply = ask_research_agent(prompt.strip(), api_key)
        st.session_state.pulse_chat.append({"role": "assistant", "content": reply})
        st.rerun()


# ==========================================
# GLOBAL FOOTER (Native Streamlit Navigation)
# ==========================================
st.markdown('<div class="footer-top-divider"></div>', unsafe_allow_html=True)

f_col1, f_col2, f_col3, f_col4 = st.columns([1.8, 1, 1, 1], gap="large")

with f_col1:
    st.markdown("""
    <div class="brand" style="font-size: 1.8rem;">PulseAI</div>
    <div class="footer-brand-desc">Live AI news, learning guides, and career search.</div>
    <div class="footer-social-label">Connect</div>
    <div class="social-row">
        <a href="https://linkedin.com" target="_blank" class="social-btn soc-in">in</a>
        <a href="https://x.com" target="_blank" class="social-btn soc-x">𝕏</a>
        <a href="https://youtube.com" target="_blank" class="social-btn soc-yt">▶</a>
        <a href="mailto:hello@example.com" class="social-btn soc-mail">✉</a>
    </div>
    <div class="powered-pill">⚡ Gemini AI</div>
    <div style="font-size: 0.78rem; color: #6b7280;">Powered by Google Gemini & Live Search</div>
    """, unsafe_allow_html=True)

with f_col2:
    st.markdown('<div class="footer-col-title">Platform</div>', unsafe_allow_html=True)
    for label, target in [("Live News", "News"), ("Learn AI", "Learn"), ("AI Jobs", "Jobs"), ("Ask Pulse", "Ask Pulse"), ("Mission", "Mission")]:
        if st.button(label, key=f"footer_nav_{target}", type="tertiary"):
            navigate_to(target)

with f_col3:
    st.markdown('<div class="footer-col-title">Topic Hubs</div>', unsafe_allow_html=True)
    for topic in ["OpenAI", "Google AI", "Anthropic", "Nvidia", "India Tech"]:
        if st.button(topic, key=f"footer_topic_{topic}", type="tertiary"):
            st.session_state.selected_topic = topic
            st.session_state.page = "News"
            st.rerun()

with f_col4:
    st.markdown("""
    <div class="footer-col-title">Project</div>
    <ul class="footer-links">
        <li><a href="https://aistudio.google.com/" target="_blank">Google AI Studio</a></li>
        <li><a href="https://streamlit.io/" target="_blank">Built with Streamlit</a></li>
        <li><a href="mailto:hello@example.com">Report an Issue</a></li>
    </ul>
    """, unsafe_allow_html=True)

st.markdown("""
<div class="footer-bottom">
    <div>© 2026 PulseAI. Open-source Agentic AI & GenAI Portal.</div>
    <div><a href="#top" style="color: #9ca3af; text-decoration: none;">Back to top ↑</a></div>
</div>
""", unsafe_allow_html=True)