import html

import streamlit as st
from views.ai_assistant import render_ai_assistant
from views.policy_comparison import render_policy_comparison
from views.policy_analysis import render_policy_analysis
from views.claim_assistance import render_claim_assistance
from views.profile import render_profile
from pathlib import Path

from auth.authentication import (
    initialize_auth,
    is_authenticated,
    logout
)

from src.vector_store import load_vector_store
from src.utils import get_uploaded_policies
from src.rag_engine import MedClaimRAG

from views.landing import render_landing
from views.login import render_login
from views.signup import render_signup

from views.home import render_home
from views.dashboard import render_dashboard
from views.my_policies import render_my_policies


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="MedClaim Navigator AI",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# CUSTOM CSS
# ==========================================

ROOT = Path(__file__).resolve().parent
CSS_PATH = ROOT / "assets" / "styles.css"

if CSS_PATH.exists():

    css = CSS_PATH.read_text(encoding="utf-8")

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )


# ==========================================
# INITIALIZE AUTHENTICATION
# ==========================================

initialize_auth()

if "current_page" not in st.session_state:
    st.session_state.current_page = "Landing"


# ==========================================
# INITIALIZE BACKEND
# ==========================================

if "vector_store" not in st.session_state:

    try:
        st.session_state.vector_store = load_vector_store()

    except Exception:
        st.session_state.vector_store = None


if "rag_engine" not in st.session_state:
    st.session_state.rag_engine = None


if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None


if "analysis_category" not in st.session_state:
    st.session_state.analysis_category = None


if "uploaded_policies" not in st.session_state:

    try:
        st.session_state.uploaded_policies = get_uploaded_policies()

    except Exception:
        st.session_state.uploaded_policies = []


# ==========================================
# INITIALIZE RAG ENGINE
# ==========================================

if (
    st.session_state.vector_store is not None
    and st.session_state.rag_engine is None
):

    try:

        st.session_state.rag_engine = MedClaimRAG(
            st.session_state.vector_store
        )

    except Exception as error:

        st.session_state.rag_engine = None
        st.warning(f"AI initialization failed: {error}")


# ==========================================
# SIDEBAR UI HELPERS (design only)
# ==========================================

def _html(markup: str):
    """Render HTML without Streamlit turning indented lines into code blocks."""
    cleaned = "".join(line.strip() for line in markup.splitlines())
    st.markdown(cleaned, unsafe_allow_html=True)


# Original logo: shield + medical cross + check badge (inline SVG)
LOGO_SVG = """
<svg viewBox="0 0 48 48" width="28" height="28" fill="none" xmlns="http://www.w3.org/2000/svg">
  <path d="M24 4L8 10v12c0 10.2 6.6 18.2 16 22 9.4-3.8 16-11.8 16-22V10L24 4z"
        fill="rgba(255,255,255,0.18)" stroke="#FFFFFF" stroke-width="2.4" stroke-linejoin="round"/>
  <path d="M24 15v14M17 22h14" stroke="#FFFFFF" stroke-width="3.4" stroke-linecap="round"/>
  <circle cx="34" cy="34" r="7" fill="#22C55E" stroke="#FFFFFF" stroke-width="2"/>
  <path d="M30.8 34.2l2.2 2.2 4-4.2" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""

PAGE_ICONS = {
    "Home": "🏠",
    "Dashboard": "📈",
    "My Policies": "📂",
    "AI Assistant": "💬",
    "Policy Comparison": "📊",
    "Policy Analysis": "🔍",
    "Claim Assistance": "📋",
    "Profile": "👤",
}


def render_brand(caption: str):
    _html(f"""
    <div class="brand">
        <div class="brand-logo">{LOGO_SVG}</div>
        <div class="brand-text">
            <div class="brand-name">MedClaim <span>AI</span></div>
            <div class="brand-caption">{html.escape(caption)}</div>
        </div>
    </div>
    """)


def _initials(full_name: str) -> str:
    parts = [p for p in (full_name or "").split() if p]
    if not parts:
        return "U"
    if len(parts) == 1:
        return parts[0][0].upper()
    return (parts[0][0] + parts[-1][0]).upper()


# ==========================================
# PUBLIC NAVIGATION
# ==========================================

def public_navigation():

    def nav_button(label, page, key):
        is_active = st.session_state.current_page == page
        if st.button(
            label,
            key=key,
            type="primary" if is_active else "secondary",
            use_container_width=True
        ):
            st.session_state.current_page = page
            st.rerun()

    with st.sidebar:

        render_brand("Health Insurance Intelligence")

        _html('<div class="sidebar-section-label">MENU</div>')

        nav_button("🏠  Home", "Landing", "nav_home")
        nav_button("🔐  Sign In", "Login", "nav_login")
        nav_button("✨  Create Account", "Signup", "nav_signup")

        _html("""
        <div class="sidebar-promo">
            <div class="promo-icon">🛡️</div>
            <div class="promo-title">Your policy, explained</div>
            <div class="promo-text">
                Upload a health insurance PDF and get clear answers
                about coverage, exclusions and claims.
            </div>
        </div>
        """)

        _html("""
        <div class="sidebar-footer">
            <div class="sidebar-secure"><i></i>Secure &amp; private</div>
            <div class="sidebar-version">MedClaim Navigator AI · v1.0</div>
        </div>
        """)


# ==========================================
# AUTHENTICATED NAVIGATION
# ==========================================

def application_navigation():

    user = st.session_state.user

    pages = [
        "Home",
        "Dashboard",
        "My Policies",
        "AI Assistant",
        "Policy Comparison",
        "Policy Analysis",
        "Claim Assistance",
        "Profile"
    ]

    with st.sidebar:

        render_brand("Your Insurance Workspace")

        _html(f"""
        <div class="sidebar-user">
            <div class="sidebar-avatar">{html.escape(_initials(user["full_name"]))}</div>
            <div class="sidebar-user-details">
                <div class="sidebar-user-name">{html.escape(user["full_name"])}</div>
                <div class="sidebar-user-email">{html.escape(user["email"])}</div>
            </div>
        </div>
        """)

        _html('<div class="sidebar-section-label">MAIN MENU</div>')

        current_page = st.session_state.current_page

        if current_page not in pages:
            current_page = "Home"

        selected = st.radio(
            "MAIN MENU",
            pages,
            index=pages.index(current_page),
            format_func=lambda p: f"{PAGE_ICONS.get(p, '•')}  {p}",
            label_visibility="collapsed"
        )

        if selected != st.session_state.current_page:

            st.session_state.current_page = selected
            st.rerun()

        _html('<div class="sidebar-section-label">SYSTEM STATUS</div>')

        kb_ready = st.session_state.vector_store is not None

        _html(f"""
        <div class="sidebar-status {'ready' if kb_ready else 'not-ready'}">
            <span></span>
            AI Knowledge Base: {'Ready' if kb_ready else 'Not Ready'}
        </div>
        """)

        if st.button("🚪  Logout", key="logout_btn", use_container_width=True):

            logout()
            st.rerun()


# ==========================================
# PAGE ROUTER
# ==========================================

def render_workspace():

    page = st.session_state.current_page

    # --------------------------------------
    # HOME
    # --------------------------------------

    if page == "Home":

        render_home()

    # --------------------------------------
    # DASHBOARD
    # --------------------------------------

    elif page == "Dashboard":

        render_dashboard()

    # --------------------------------------
    # MY POLICIES
    # --------------------------------------

    elif page == "My Policies":

        render_my_policies()

    # --------------------------------------
    # AI ASSISTANT
    # --------------------------------------

    elif page == "AI Assistant":

        render_ai_assistant(
            st.session_state.get("rag_engine")
        )

    # --------------------------------------
    # POLICY COMPARISON
    # --------------------------------------

    elif page == "Policy Comparison":

        render_policy_comparison(
            st.session_state.get("rag_engine")
        )

    # --------------------------------------
    # POLICY ANALYSIS
    # --------------------------------------

    elif page == "Policy Analysis":

        render_policy_analysis(
            st.session_state.get("rag_engine")
        )

    # --------------------------------------
    # CLAIM ASSISTANCE
    # --------------------------------------

    elif page == "Claim Assistance":

        render_claim_assistance(
            st.session_state.get("rag_engine")
        )

    # --------------------------------------
    # PROFILE
    # --------------------------------------

    elif page == "Profile":

        render_profile()

    # --------------------------------------
    # UNKNOWN PAGE
    # --------------------------------------

    else:

        st.error("Page not found.")

        if st.button("Return to Home"):

            st.session_state.current_page = "Home"
            st.rerun()


# ==========================================
# MAIN APPLICATION
# ==========================================

if is_authenticated():

    application_navigation()
    render_workspace()

else:

    if st.session_state.current_page not in [
        "Landing",
        "Login",
        "Signup"
    ]:

        st.session_state.current_page = "Landing"

    public_navigation()

    if st.session_state.current_page == "Landing":

        render_landing()

    elif st.session_state.current_page == "Login":

        render_login()

    elif st.session_state.current_page == "Signup":

        render_signup()