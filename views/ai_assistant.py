# views/ai_assistant.py

import streamlit as st

from views.common import render_ai_result


# ----------------------------------------------------------------------
# ICONS (inline SVG, monochrome line icons)
# ----------------------------------------------------------------------
_SVG = (
    '<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" '
    'stroke="currentColor" stroke-width="1.75" stroke-linecap="round" '
    'stroke-linejoin="round">{p}</svg>'
)

_ICON_SPARK = _SVG.format(
    s=18,
    p='<path d="M12 3l1.9 5.8L20 11l-6.1 2.2L12 19l-1.9-5.8L4 11l6.1-2.2L12 3z"/>'
)
_ICON_SHIELD = _SVG.format(
    s=24,
    p='<path d="M12 3l7 3v5c0 4.5-3 8.2-7 10-4-1.8-7-5.5-7-10V6l7-3z"/>'
      '<path d="M12 8v4M12 16h.01"/>'
)
_ICON_DOC = _SVG.format(
    s=24,
    p='<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/>'
      '<path d="M14 3v5h5M9 13h6M9 17h4"/>'
)


# ----------------------------------------------------------------------
# THEME (Polished ChatGPT-Style Dark UI for Showcase / LinkedIn)
# ----------------------------------------------------------------------
_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
    --gpt-bg: #212121;
    --gpt-sidebar: #171717;
    --gpt-surface: #2f2f2f;
    --gpt-surface-2: #383838;
    --gpt-border: rgba(255, 255, 255, 0.09);
    --gpt-border-strong: rgba(255, 255, 255, 0.16);
    --gpt-text: #ececec;
    --gpt-muted: #9b9b9b;
    --gpt-accent: #10a37f;
    --gpt-accent-soft: rgba(16, 163, 127, 0.14);
}

/* ---------- Global Canvas & Font ---------- */
html, body, [class*="css"], .stApp {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
}

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
section.main {
    background-color: var(--gpt-bg) !important;
    color: var(--gpt-text) !important;
}

[data-testid="stHeader"] {
    background: transparent !important;
}

[data-testid="stAppDeployButton"], .stDeployButton,
[data-testid="stMainMenu"], #MainMenu, footer {
    display: none !important;
}

/* ---------- Main Column Geometry ---------- */
[data-testid="stMainBlockContainer"], .block-container {
    max-width: 780px !important;
    padding-top: 1.5rem !important;
    padding-bottom: 8.5rem !important;
    padding-left: 1.5rem !important;
    padding-right: 1.5rem !important;
    margin: 0 auto !important;
}

:is([data-testid="stMain"], section.main) :is(p, li, label, span, div) {
    color: var(--gpt-text);
}

/* ---------- Force Dark Sidebar (Fixes White Sidebar Override) ---------- */
[data-testid="stSidebar"],
[data-testid="stSidebar"] > div,
[data-testid="stSidebarContent"],
[data-testid="stSidebarUserContent"],
section[data-testid="stSidebar"] {
    background-color: var(--gpt-sidebar) !important;
    border-right: 1px solid var(--gpt-border) !important;
}

[data-testid="stSidebar"] * {
    color: #d1d5db !important;
}

[data-testid="stSidebar"] [class*="card"],
[data-testid="stSidebar"] [class*="profile"],
[data-testid="stSidebar"] [class*="user"],
[data-testid="stSidebar"] [class*="status"] {
    background-color: #212121 !important;
    border: 1px solid var(--gpt-border) !important;
    border-radius: 12px !important;
    box-shadow: none !important;
}

[data-testid="stSidebar"] :is([class*="card"], [class*="profile"], [class*="user"], [class*="status"])
:is([class*="card"], [class*="profile"], [class*="user"], [class*="status"]) {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
}

/* Sidebar Navigation Items */
[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 4px !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label {
    background: transparent !important;
    border: 1px solid transparent !important;
    border-radius: 10px !important;
    padding: 9px 12px !important;
    margin: 0 !important;
    box-shadow: none !important;
    transition: background 0.15s ease !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background-color: #242424 !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover * {
    color: #ffffff !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background-color: var(--gpt-surface) !important;
    border-color: var(--gpt-border) !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) * {
    color: #ffffff !important;
    font-weight: 600 !important;
}
/* Hide default radio circles cleanly */
[data-testid="stSidebar"] [data-baseweb="radio"] > div:first-of-type,
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-of-type:not(:last-child) {
    display: none !important;
}
[data-testid="stSidebar"] :is(hr, [class*="divider"], [class*="separator"]) {
    background-color: var(--gpt-border) !important;
    border-color: var(--gpt-border) !important;
    opacity: 1 !important;
}

/* ---------- Top Header Bar ---------- */
.gpt-topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.25rem 0 1rem 0;
    margin-bottom: 1rem;
    border-bottom: 1px solid var(--gpt-border);
}
.gpt-brand {
    display: flex;
    align-items: center;
    gap: 10px;
}
.gpt-brand-icon {
    width: 32px;
    height: 32px;
    border-radius: 9px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--gpt-surface);
    border: 1px solid var(--gpt-border-strong);
    color: #ffffff !important;
}
.gpt-brand-title {
    font-size: 1.08rem;
    font-weight: 600;
    color: #ffffff !important;
    letter-spacing: -0.015em;
}
.gpt-status-pill {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    font-size: 0.76rem;
    font-weight: 500;
    color: #d1d5db !important;
    background: var(--gpt-surface);
    border: 1px solid var(--gpt-border);
    padding: 5px 12px;
    border-radius: 999px;
}
.gpt-status-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--gpt-accent);
    box-shadow: 0 0 8px rgba(16, 163, 127, 0.7);
}

/* ---------- Dark Selectbox & Clear Button (Fixes White Box) ---------- */
[data-testid="stHorizontalBlock"] {
    align-items: center !important;
    gap: 0.75rem !important;
}

[data-testid="stSelectbox"] [data-baseweb="select"],
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stSelectbox"] [data-baseweb="select"] > div > div {
    background-color: var(--gpt-surface) !important;
    border-color: var(--gpt-border-strong) !important;
    color: #ffffff !important;
    border-radius: 12px !important;
}
[data-testid="stSelectbox"] [data-baseweb="select"] > div {
    border: 1px solid var(--gpt-border-strong) !important;
    min-height: 42px !important;
    padding: 0 10px !important;
    transition: background-color 0.15s ease, border-color 0.15s ease !important;
}
[data-testid="stSelectbox"] [data-baseweb="select"] > div:hover {
    background-color: var(--gpt-surface-2) !important;
    border-color: rgba(255, 255, 255, 0.28) !important;
}
[data-testid="stSelectbox"] [data-baseweb="select"] span,
[data-testid="stSelectbox"] [data-baseweb="select"] div {
    color: #ffffff !important;
    font-size: 0.88rem !important;
    font-weight: 500 !important;
}
[data-testid="stSelectbox"] [data-baseweb="select"] svg {
    fill: var(--gpt-muted) !important;
    color: var(--gpt-muted) !important;
}

/* Dropdown Popover Menu */
[data-baseweb="popover"],
[data-baseweb="popover"] > div,
[data-baseweb="popover"] [data-baseweb="menu"],
[data-baseweb="popover"] ul {
    background-color: var(--gpt-surface) !important;
    border: 1px solid var(--gpt-border-strong) !important;
    border-radius: 12px !important;
}
[data-baseweb="popover"] li {
    background-color: transparent !important;
    color: var(--gpt-text) !important;
    font-size: 0.88rem !important;
}
[data-baseweb="popover"] li:hover,
[data-baseweb="popover"] li[aria-selected="true"] {
    background-color: var(--gpt-surface-2) !important;
    color: #ffffff !important;
}

/* Clear Chat Button */
.stButton > button,
[data-testid="stBaseButton-secondary"] {
    background-color: var(--gpt-surface) !important;
    color: var(--gpt-text) !important;
    border: 1px solid var(--gpt-border-strong) !important;
    border-radius: 12px !important;
    min-height: 42px !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
    box-shadow: none !important;
    transition: all 0.15s ease !important;
}
.stButton > button p {
    color: var(--gpt-text) !important;
}
.stButton > button:hover,
[data-testid="stBaseButton-secondary"]:hover {
    background-color: var(--gpt-surface-2) !important;
    border-color: rgba(255, 255, 255, 0.28) !important;
    color: #ffffff !important;
}

.gpt-meta {
    font-size: 0.75rem;
    color: var(--gpt-muted) !important;
    margin: 0.4rem 0 0.5rem 2px;
}

/* ---------- Empty State ---------- */
.gpt-empty {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 8vh 0 2vh 0;
}
.gpt-empty-logo {
    width: 48px;
    height: 48px;
    border-radius: 50%;
    background: var(--gpt-surface);
    border: 1px solid var(--gpt-border-strong);
    display: flex;
    align-items: center;
    justify-content: center;
    color: #ffffff !important;
    margin-bottom: 18px;
}
.gpt-empty-title {
    font-size: 1.65rem;
    font-weight: 600;
    color: #ffffff !important;
    letter-spacing: -0.02em;
    margin-bottom: 6px;
}
.gpt-empty-sub {
    font-size: 0.9rem;
    color: var(--gpt-muted) !important;
    margin-bottom: 28px;
}
.gpt-prompts {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 10px;
    width: 100%;
    max-width: 680px;
}
.gpt-prompt-card {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    text-align: left;
    background: rgba(255, 255, 255, 0.02);
    border: 1px solid var(--gpt-border);
    border-radius: 14px;
    padding: 14px 16px;
    font-size: 0.86rem;
    line-height: 1.4;
    color: var(--gpt-text) !important;
    transition: background 0.15s ease, border-color 0.15s ease;
}
.gpt-prompt-card:hover {
    background: var(--gpt-surface);
    border-color: var(--gpt-border-strong);
}
.gpt-prompt-arrow {
    color: var(--gpt-muted) !important;
    font-size: 0.9rem;
}

/* ---------- Notices ---------- */
.gpt-notice {
    text-align: center;
    background: var(--gpt-surface);
    border: 1px solid var(--gpt-border);
    border-radius: 16px;
    padding: 44px 28px;
    margin-top: 32px;
}
.gpt-notice-icon {
    width: 48px;
    height: 48px;
    border-radius: 12px;
    margin: 0 auto 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--gpt-bg);
    border: 1px solid var(--gpt-border-strong);
    color: var(--gpt-muted) !important;
}
.gpt-notice-title {
    font-size: 1.08rem;
    font-weight: 600;
    color: #ffffff !important;
    margin-bottom: 6px;
}
.gpt-notice-text {
    font-size: 0.88rem;
    color: var(--gpt-muted) !important;
    line-height: 1.6;
    max-width: 420px;
    margin: 0 auto;
}
.gpt-notice-text b {
    color: #ffffff !important;
    font-weight: 600;
}

/* ---------- Chat Thread Alignment (Fixes Floating User Bubble) ---------- */
[data-testid="stChatMessage"] {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    border-radius: 0 !important;
    padding: 14px 0 !important;
    gap: 14px !important;
    align-items: flex-start !important;
    width: 100% !important;
}

/* User Message: Clean Right-Aligned ChatGPT Pill */
[data-testid="stChatMessageAvatarUser"] {
    display: none !important;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
    display: flex !important;
    justify-content: flex-end !important;
    flex-direction: row !important;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"] {
    background-color: var(--gpt-surface) !important;
    border: 1px solid var(--gpt-border) !important;
    border-radius: 20px 20px 6px 20px !important;
    padding: 11px 18px !important;
    max-width: 75% !important;
    width: fit-content !important;
    flex: 0 1 auto !important;
    margin-left: auto !important;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stMarkdownContainer"],
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) p {
    margin: 0 !important;
    padding: 0 !important;
    color: #ffffff !important;
    font-size: 0.95rem !important;
    line-height: 1.55 !important;
    width: fit-content !important;
}

/* Assistant Message: Emerald-Accented Avatar + Clean Editorial Typography */
[data-testid="stChatMessageAvatarAssistant"] {
    width: 32px !important;
    height: 32px !important;
    min-width: 32px !important;
    border-radius: 50% !important;
    background-color: var(--gpt-accent-soft) !important;
    border: 1px solid rgba(16, 163, 127, 0.35) !important;
    margin-top: 2px !important;
}
[data-testid="stChatMessageAvatarAssistant"] * {
    color: var(--gpt-accent) !important;
    fill: var(--gpt-accent) !important;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stChatMessageContent"] {
    background: transparent !important;
    flex: 1 !important;
    min-width: 0 !important;
    padding-top: 2px !important;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) p {
    margin-bottom: 0.8rem !important;
    line-height: 1.7 !important;
    font-size: 0.95rem !important;
    color: var(--gpt-text) !important;
}
[data-testid="stChatMessageContent"] strong {
    color: #ffffff !important;
    font-weight: 600 !important;
}
[data-testid="stChatMessageContent"] li {
    line-height: 1.7 !important;
    margin-bottom: 0.35rem !important;
    color: var(--gpt-text) !important;
}
[data-testid="stChatMessageContent"] :is(h1, h2, h3) {
    font-size: 0.73rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
    color: var(--gpt-muted) !important;
    margin: 8px 0 10px !important;
}

/* ---------- Sleek Dark Alerts & Expanders (Fixes Yellow Relevance Box) ---------- */
[data-testid="stAlert"],
[data-testid="stAlert"] > div {
    background-color: #28292b !important;
    border: 1px solid var(--gpt-border-strong) !important;
    border-left: 3px solid var(--gpt-accent) !important;
    border-radius: 10px !important;
    color: var(--gpt-text) !important;
    padding: 0.7rem 1rem !important;
}
[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlert"] div {
    color: #e5e7eb !important;
    font-size: 0.86rem !important;
    font-weight: 500 !important;
}
[data-testid="stAlert"] svg {
    fill: var(--gpt-accent) !important;
    color: var(--gpt-accent) !important;
}

[data-testid="stChatMessageContent"] [data-testid="stExpander"],
[data-testid="stChatMessageContent"] details {
    background-color: #262626 !important;
    border: 1px solid var(--gpt-border) !important;
    border-radius: 12px !important;
    margin-top: 0.5rem !important;
}
[data-testid="stChatMessageContent"] details summary {
    color: #d1d5db !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
}

[data-stale="true"], [data-stale="true"] * {
    opacity: 1 !important;
    transition: none !important;
}
code {
    background-color: var(--gpt-surface) !important;
    color: #f3f4f6 !important;
    border-radius: 6px !important;
    padding: 2px 6px !important;
}
hr {
    border-color: var(--gpt-border) !important;
    margin: 1.25rem 0 !important;
}

/* ---------- Bottom ChatGPT Pill Input ---------- */
[data-testid="stBottom"], [data-testid="stBottom"] > div {
    background: linear-gradient(to top, var(--gpt-bg) 80%, rgba(33, 33, 33, 0)) !important;
}
[data-testid="stBottomBlockContainer"] {
    max-width: 780px !important;
    margin: 0 auto !important;
    padding: 0 1.5rem 1.4rem 1.5rem !important;
}
[data-testid="stChatInput"] {
    background-color: var(--gpt-surface) !important;
    border: 1px solid var(--gpt-border-strong) !important;
    border-radius: 26px !important;
    padding: 4px 8px 4px 16px !important;
    box-shadow: 0 6px 24px rgba(0, 0, 0, 0.35) !important;
    transition: border-color 0.15s ease !important;
}
[data-testid="stChatInput"]:focus-within {
    border-color: rgba(255, 255, 255, 0.34) !important;
}
[data-testid="stChatInput"] > div {
    background: transparent !important;
    border: none !important;
}
[data-testid="stChatInput"] textarea {
    background: transparent !important;
    color: #ffffff !important;
    caret-color: #ffffff !important;
    font-size: 0.95rem !important;
}
[data-testid="stChatInput"] textarea::placeholder {
    color: var(--gpt-muted) !important;
    opacity: 1 !important;
}
[data-testid="stChatInput"] button {
    background-color: #ffffff !important;
    color: #171717 !important;
    border-radius: 50% !important;
    width: 32px !important;
    height: 32px !important;
    border: none !important;
}
[data-testid="stChatInput"] button:disabled {
    background-color: #424242 !important;
    color: #212121 !important;
}
[data-testid="stChatInput"] button svg {
    fill: currentColor !important;
}

/* ---------- Spinner & Scrollbar ---------- */
[data-testid="stSpinner"] * {
    color: var(--gpt-muted) !important;
}
::-webkit-scrollbar {
    width: 8px;
    height: 8px;
}
::-webkit-scrollbar-thumb {
    background: #3a3a3a;
    border-radius: 8px;
}
::-webkit-scrollbar-track {
    background: transparent;
}
</style>
"""


def _html(markup: str):
    """Render HTML without Streamlit turning indented lines into code blocks."""
    cleaned = " ".join(line.strip() for line in markup.splitlines())
    st.markdown(cleaned, unsafe_allow_html=True)


def _header(ready: bool):
    status = (
        '<div class="gpt-status-pill"><span class="gpt-status-dot"></span>'
        'Knowledge base ready</div>'
        if ready else ""
    )
    _html(f"""
    <div class="gpt-topbar">
        <div class="gpt-brand">
            <div class="gpt-brand-icon">{_ICON_SPARK}</div>
            <div class="gpt-brand-title">Policy Assistant</div>
        </div>
        {status}
    </div>
    """)


def render_ai_assistant(rag):

    # ------------------------------------------------------------------
    # THEME
    # ------------------------------------------------------------------
    _html(_CSS)

    # ------------------------------------------------------------------
    # HEADER
    # ------------------------------------------------------------------
    _header(ready=rag is not None)

    if rag is None:
        _html(f"""
        <div class="gpt-notice">
            <div class="gpt-notice-icon">{_ICON_SHIELD}</div>
            <div class="gpt-notice-title">Assistant not ready</div>
            <div class="gpt-notice-text">
                The policy knowledge base hasn't been built yet.
                Go to <b>My Policies</b> and build it to get started.
            </div>
        </div>
        """)
        return

    # ------------------------------------------------------------------
    # LOAD AVAILABLE POLICIES
    # ------------------------------------------------------------------
    try:
        policy_names = rag.get_policy_names()
    except Exception as error:
        st.error(f"Unable to load policy names: {error}")
        return

    if not policy_names:
        _html(f"""
        <div class="gpt-notice">
            <div class="gpt-notice-icon">{_ICON_DOC}</div>
            <div class="gpt-notice-title">No policies available</div>
            <div class="gpt-notice-text">
                Upload and prepare a policy in <b>My Policies</b>
                before using the assistant.
            </div>
        </div>
        """)
        return

    # ------------------------------------------------------------------
    # SELECT POLICY + CLEAR CHAT
    # ------------------------------------------------------------------
    select_col, clear_col = st.columns([5.2, 1])

    with select_col:
        selected_policy = st.selectbox(
            "Choose your policy",
            options=policy_names,
            key="ai_selected_policy",
            label_visibility="collapsed"
        )

    # ------------------------------------------------------------------
    # MAINTAIN SEPARATE CHAT HISTORIES FOR EACH POLICY
    # ------------------------------------------------------------------
    if "policy_chat_histories" not in st.session_state:
        st.session_state.policy_chat_histories = {}

    chat_histories = st.session_state.policy_chat_histories

    if selected_policy not in chat_histories:
        chat_histories[selected_policy] = []

    chat_history = chat_histories[selected_policy]

    with clear_col:
        if st.button("Clear chat", use_container_width=True):
            st.session_state.policy_chat_histories[selected_policy] = []
            st.rerun()

    # ------------------------------------------------------------------
    # CHAT STATUS
    # ------------------------------------------------------------------
    message_count = len(chat_history)

    if message_count:
        _html(
            f'<div class="gpt-meta">{message_count} '
            f'message{"s" if message_count != 1 else ""} in this '
            f'conversation</div>'
        )

    # ------------------------------------------------------------------
    # CHAT INPUT
    # ------------------------------------------------------------------
    question = st.chat_input(
        "Message Policy Assistant...",
        key="ai_chat_input"
    )

    # ------------------------------------------------------------------
    # EMPTY STATE
    # ------------------------------------------------------------------
    if not chat_history and not question:
        _html(f"""
        <div class="gpt-empty">
            <div class="gpt-empty-logo">{_ICON_SPARK}</div>
            <div class="gpt-empty-title">
                How can I help with your policy?
            </div>
            <div class="gpt-empty-sub">
                Ask about coverage, exclusions, waiting periods, or claims.
            </div>
            <div class="gpt-prompts">
                <div class="gpt-prompt-card">
                    <span>What is covered under my policy?</span>
                    <span class="gpt-prompt-arrow">&#8599;</span>
                </div>
                <div class="gpt-prompt-card">
                    <span>What are the waiting periods?</span>
                    <span class="gpt-prompt-arrow">&#8599;</span>
                </div>
                <div class="gpt-prompt-card">
                    <span>What is not covered?</span>
                    <span class="gpt-prompt-arrow">&#8599;</span>
                </div>
                <div class="gpt-prompt-card">
                    <span>How do I make a claim?</span>
                    <span class="gpt-prompt-arrow">&#8599;</span>
                </div>
            </div>
        </div>
        """)

    # ------------------------------------------------------------------
    # DISPLAY PREVIOUS MESSAGES
    # ------------------------------------------------------------------
    for item in chat_history:

        with st.chat_message(item["role"]):

            if item["role"] == "user":
                st.markdown(item["content"])

            else:
                render_ai_result(item["result"])

    # ------------------------------------------------------------------
    # PROCESS NEW QUESTION
    # ------------------------------------------------------------------
    if question:

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner("Reviewing your policy..."):

                try:

                    result = rag.ask_question(
                        question,
                        source=selected_policy
                    )

                    render_ai_result(result)

                    # Save user message
                    st.session_state.policy_chat_histories[
                        selected_policy
                    ].append({
                        "role": "user",
                        "content": question
                    })

                    # Save assistant response
                    st.session_state.policy_chat_histories[
                        selected_policy
                    ].append({
                        "role": "assistant",
                        "result": result
                    })

                except Exception as error:

                    st.error(
                        f"Unable to generate an answer: {error}"
                    )