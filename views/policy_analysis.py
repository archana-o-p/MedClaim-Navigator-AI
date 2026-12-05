# views/policy_analysis.py

import html

import streamlit as st

from views.common import render_ai_result


ANALYSIS_OPTIONS = {
    "Waiting Periods": (
        "Explain all waiting periods in the policy, including initial "
        "waiting period, pre-existing disease waiting period and specific "
        "disease waiting periods. Include the applicable conditions."
    ),

    "Room Rent and Hospital Charges": (
        "Explain room rent limits, room category eligibility, ICU limits "
        "and any proportionate deductions or restrictions."
    ),

    "Co-payment and Deductible": (
        "Explain all co-payment and deductible conditions, including "
        "when they apply and how they may affect the policyholder."
    ),

    "Exclusions": (
        "Explain the permanent exclusions, general exclusions and "
        "important expenses or treatments that are not covered."
    ),

    "Restoration Benefits": (
        "Explain the restoration or recharge benefit, its conditions, "
        "limits and situations in which it can be used."
    ),

    "No Claim Bonus": (
        "Explain the no claim bonus or cumulative bonus, including "
        "how it increases, its maximum limit and how claims affect it."
    ),

    "Policy Renewal and Grace Period": (
        "Explain the renewal process, grace period, policy continuity, "
        "lapse conditions and portability provisions."
    ),

    "Custom Question": ""
}


# ----------------------------------------------------------------------
# ICONS (inline SVG, monochrome line icons matching AI Assistant & Policies)
# ----------------------------------------------------------------------
_SVG = (
    '<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" '
    'stroke="currentColor" stroke-width="1.75" stroke-linecap="round" '
    'stroke-linejoin="round">{p}</svg>'
)

_ICON_SEARCH = _SVG.format(
    s=20,
    p='<circle cx="11" cy="11" r="7"/><path d="M21 21l-4.35-4.35"/>'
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
_ICON_TARGET = _SVG.format(
    s=18,
    p='<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/>'
      '<circle cx="12" cy="12" r="1"/>'
)
_ICON_INFO = _SVG.format(
    s=16,
    p='<circle cx="12" cy="12" r="9"/><path d="M12 16v-4M12 8h.01"/>'
)


# ----------------------------------------------------------------------
# THEME (Isolated Dark Classes — Zero Light-Theme Collision)
# ----------------------------------------------------------------------
_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
    --gpt-bg: #212121;
    --gpt-sidebar: #171717;
    --gpt-surface: #2a2a2a;
    --gpt-surface-2: #343434;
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
    padding-bottom: 5rem !important;
    padding-left: 1.5rem !important;
    padding-right: 1.5rem !important;
    margin: 0 auto !important;
}

:is([data-testid="stMain"], section.main) :is(p, li, label, span, div) {
    color: var(--gpt-text);
}

/* ---------- Force Dark Sidebar ---------- */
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
.mc-pa-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    padding: 0.25rem 0 1.15rem 0;
    margin-bottom: 1.5rem;
    border-bottom: 1px solid var(--gpt-border);
}
.mc-pa-header-left {
    display: flex;
    align-items: center;
    gap: 12px;
}
.mc-pa-header-icon {
    width: 38px;
    height: 38px;
    border-radius: 10px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--gpt-surface);
    border: 1px solid var(--gpt-border-strong);
    color: #ffffff !important;
}
.mc-pa-title {
    font-size: 1.15rem;
    font-weight: 600;
    color: #ffffff !important;
    letter-spacing: -0.015em;
    line-height: 1.25;
}
.mc-pa-sub {
    font-size: 0.82rem;
    color: var(--gpt-muted) !important;
    margin-top: 2px;
    line-height: 1.45;
}

/* ---------- Section Headings ---------- */
.mc-pa-sec {
    margin: 1.5rem 0 0.85rem 0;
}
.mc-pa-sec-title {
    font-size: 0.96rem;
    font-weight: 600;
    color: #ffffff !important;
    line-height: 1.25;
}
.mc-pa-sec-sub {
    font-size: 0.8rem;
    color: var(--gpt-muted) !important;
    margin-top: 2px;
}

/* ---------- Empty / Not Ready State ---------- */
.mc-pa-state {
    text-align: center;
    background: #262626;
    border: 1px solid var(--gpt-border);
    border-radius: 16px;
    padding: 44px 28px;
    margin-top: 24px;
}
.mc-pa-state-icon {
    width: 48px;
    height: 48px;
    border-radius: 12px;
    margin: 0 auto 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--gpt-surface);
    border: 1px solid var(--gpt-border-strong);
    color: var(--gpt-muted) !important;
}
.mc-pa-state-title {
    font-size: 1.06rem;
    font-weight: 600;
    color: #ffffff !important;
    margin-bottom: 6px;
}
.mc-pa-state-text {
    font-size: 0.86rem;
    color: var(--gpt-muted) !important;
    line-height: 1.6;
    max-width: 420px;
    margin: 0 auto;
}
.mc-pa-state-text b {
    color: #ffffff !important;
    font-weight: 600;
}

/* ---------- Dark Selectboxes (Aligned 2-Column Row) ---------- */
[data-testid="stHorizontalBlock"] {
    align-items: flex-start !important;
    gap: 0.85rem !important;
}
html body .stApp [data-testid="stSelectbox"] label,
html body .stApp [data-testid="stSelectbox"] label p {
    font-size: 0.78rem !important;
    font-weight: 500 !important;
    color: var(--gpt-muted) !important;
    margin-bottom: 4px !important;
}
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"],
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div,
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div > div {
    background-color: var(--gpt-surface) !important;
    border-color: var(--gpt-border-strong) !important;
    color: #ffffff !important;
    border-radius: 12px !important;
}
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div {
    border: 1px solid var(--gpt-border-strong) !important;
    min-height: 44px !important;
    padding: 0 10px !important;
    transition: background-color 0.15s ease, border-color 0.15s ease !important;
}
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div:hover,
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within {
    background-color: var(--gpt-surface-2) !important;
    border-color: rgba(255, 255, 255, 0.28) !important;
}
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] span,
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] div {
    color: #ffffff !important;
    font-size: 0.88rem !important;
    font-weight: 500 !important;
}
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] svg {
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
    font-size: 0.86rem !important;
}
[data-baseweb="popover"] li:hover,
[data-baseweb="popover"] li[aria-selected="true"] {
    background-color: var(--gpt-surface-2) !important;
    color: #ffffff !important;
}

/* ---------- Info Note & Focus Card ---------- */
.mc-pa-note {
    display: flex;
    align-items: center;
    gap: 10px;
    background: #262626;
    border: 1px solid var(--gpt-border);
    border-radius: 12px;
    padding: 11px 14px;
    font-size: 0.82rem;
    color: var(--gpt-muted) !important;
    margin: 12px 0 14px 0;
}
.mc-pa-note svg {
    color: var(--gpt-accent) !important;
    flex-shrink: 0;
}
.mc-pa-note b {
    color: #ffffff !important;
    font-weight: 600;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #262626 !important;
    border: 1px solid var(--gpt-border) !important;
    border-left: 3px solid var(--gpt-accent) !important;
    border-radius: 14px !important;
    padding: 14px 16px !important;
    margin-bottom: 14px !important;
}

.mc-pa-request {
    display: flex;
    align-items: flex-start;
    gap: 12px;
}
.mc-pa-request-icon {
    width: 34px;
    height: 34px;
    border-radius: 9px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--gpt-accent-soft);
    border: 1px solid rgba(16, 163, 127, 0.3);
    color: var(--gpt-accent) !important;
    margin-top: 2px;
}
.mc-pa-request-title {
    font-size: 0.9rem;
    font-weight: 600;
    color: #ffffff !important;
    margin-bottom: 4px;
}
.mc-pa-request-text {
    font-size: 0.84rem;
    color: var(--gpt-muted) !important;
    line-height: 1.55;
}

/* ---------- Dark Text Area (Custom Question) ---------- */
[data-testid="stTextArea"] label,
[data-testid="stTextArea"] label p {
    font-size: 0.78rem !important;
    font-weight: 500 !important;
    color: var(--gpt-muted) !important;
    margin-bottom: 4px !important;
}
[data-testid="stTextArea"] textarea {
    background-color: #1e1e1e !important;
    color: #ffffff !important;
    border: 1px solid var(--gpt-border-strong) !important;
    border-radius: 12px !important;
    padding: 12px 14px !important;
    font-size: 0.88rem !important;
    line-height: 1.6 !important;
    caret-color: #ffffff !important;
    transition: border-color 0.15s ease !important;
}
[data-testid="stTextArea"] textarea::placeholder {
    color: var(--gpt-muted) !important;
    opacity: 1 !important;
}
[data-testid="stTextArea"] textarea:focus {
    border-color: rgba(255, 255, 255, 0.34) !important;
    box-shadow: none !important;
}

/* ---------- Primary Action Button ---------- */
[data-testid="stBaseButton-primary"],
.stButton > button[kind="primary"] {
    background-color: #ffffff !important;
    color: #171717 !important;
    border: none !important;
    border-radius: 12px !important;
    min-height: 44px !important;
    font-size: 0.9rem !important;
    font-weight: 600 !important;
    box-shadow: none !important;
    margin-top: 4px !important;
    transition: background-color 0.15s ease !important;
}
[data-testid="stBaseButton-primary"] p,
.stButton > button[kind="primary"] p {
    color: #171717 !important;
    font-weight: 600 !important;
}
[data-testid="stBaseButton-primary"]:hover,
.stButton > button[kind="primary"]:hover {
    background-color: #e5e5e5 !important;
}

/* ---------- Result Output & Alerts ---------- */
[data-testid="stAlert"],
[data-testid="stAlert"] > div {
    background-color: #28292b !important;
    border: 1px solid var(--gpt-border-strong) !important;
    border-left: 3px solid var(--gpt-accent) !important;
    border-radius: 10px !important;
    color: var(--gpt-text) !important;
}
[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlert"] div {
    color: #e5e7eb !important;
    font-size: 0.86rem !important;
}
[data-testid="stAlert"] svg {
    fill: var(--gpt-accent) !important;
    color: var(--gpt-accent) !important;
}

[data-testid="stExpander"],
details {
    background-color: #262626 !important;
    border: 1px solid var(--gpt-border) !important;
    border-radius: 12px !important;
}
details summary {
    color: #d1d5db !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
}

hr {
    border-color: var(--gpt-border) !important;
    margin: 1.25rem 0 !important;
}
[data-testid="stSpinner"] * {
    color: var(--gpt-muted) !important;
}
</style>
"""


def _html(markup: str):
    """Render HTML without Streamlit turning indented lines into code blocks."""
    cleaned = " ".join(line.strip() for line in markup.splitlines())
    st.markdown(cleaned, unsafe_allow_html=True)


def _section(title: str, subtitle: str):
    _html(f"""
    <div class="mc-pa-sec">
        <div class="mc-pa-sec-title">{title}</div>
        <div class="mc-pa-sec-sub">{subtitle}</div>
    </div>
    """)


def _state(icon_svg: str, title: str, text: str):
    _html(f"""
    <div class="mc-pa-state">
        <div class="mc-pa-state-icon">{icon_svg}</div>
        <div class="mc-pa-state-title">{title}</div>
        <div class="mc-pa-state-text">{text}</div>
    </div>
    """)


def render_policy_analysis(rag):

    # ------------------------------------------------------------------
    # THEME
    # ------------------------------------------------------------------
    _html(_CSS)

    # ------------------------------------------------------------------
    # HEADER
    # ------------------------------------------------------------------
    _html(f"""
    <div class="mc-pa-header">
        <div class="mc-pa-header-left">
            <div class="mc-pa-header-icon">{_ICON_SEARCH}</div>
            <div>
                <div class="mc-pa-title">Policy Analysis</div>
                <div class="mc-pa-sub">
                    Get clear explanations of important policy conditions,
                    based on your own documents.
                </div>
            </div>
        </div>
    </div>
    """)

    if rag is None:
        _state(
            _ICON_SHIELD,
            "Your policies aren't ready yet",
            "Prepare your policies in <b>My Policies</b> before "
            "analysing them."
        )
        return

    try:
        policy_names = rag.get_policy_names()
    except Exception as error:
        st.error(f"Unable to load policy names: {error}")
        return

    if not policy_names:
        _state(
            _ICON_DOC,
            "No policies found",
            "Upload and prepare a policy in <b>My Policies</b> to begin."
        )
        return

    # ------------------------------------------------------------------
    # CHOOSE WHAT TO ANALYSE
    # ------------------------------------------------------------------
    _section("What would you like to know?", "Choose a policy and a topic.")

    pick_left, pick_right = st.columns(2)

    with pick_left:
        selected_policy = st.selectbox(
            "Your policies",
            options=policy_names,
            key="analysis_policy"
        )

    with pick_right:
        category = st.selectbox(
            "Choose an analysis category",
            options=list(ANALYSIS_OPTIONS.keys()),
            key="analysis_category_select"
        )

    _html(f"""
    <div class="mc-pa-note">
        {_ICON_INFO}
        <span>
            The analysis uses only the <b>selected policy</b>
            and its available document extracts.
        </span>
    </div>
    """)

    if category == "Custom Question":
        question = st.text_area(
            "Enter your question",
            placeholder="Example: Does this policy have a room rent limit?",
            height=120,
            key="custom_analysis_question"
        )
    else:
        question = ANALYSIS_OPTIONS[category]

        with st.container(border=True):
            _html(f"""
            <div class="mc-pa-request">
                <div class="mc-pa-request-icon">{_ICON_TARGET}</div>
                <div>
                    <div class="mc-pa-request-title">
                        What we'll look at: {html.escape(category)}
                    </div>
                    <div class="mc-pa-request-text">{html.escape(question)}</div>
                </div>
            </div>
            """)

    # ------------------------------------------------------------------
    # CLEAR OLD RESULTS WHEN THE SELECTION CHANGES
    # ------------------------------------------------------------------
    analysis_signature = (
        selected_policy,
        category,
        question.strip()
    )

    previous_signature = st.session_state.get(
        "analysis_result_signature"
    )

    if previous_signature != analysis_signature:
        st.session_state.pop("analysis_result", None)
        st.session_state.analysis_result_signature = analysis_signature

    # ------------------------------------------------------------------
    # RUN ANALYSIS
    # ------------------------------------------------------------------
    if st.button(
        "Analyse Policy",
        type="primary",
        use_container_width=True
    ):
        if not question.strip():
            st.warning("Please enter a question.")
            return

        with st.spinner("Analysing the selected policy..."):
            try:
                result = rag.analyze_policy(
                    question.strip(),
                    source=selected_policy
                )

                st.session_state.analysis_result = result
                st.session_state.analysis_result_signature = analysis_signature

            except Exception as error:
                st.error(f"Policy analysis failed: {error}")
                return

    # ------------------------------------------------------------------
    # DISPLAY RESULT
    # ------------------------------------------------------------------
    result = st.session_state.get("analysis_result")

    if result:
        _section(
            "Your analysis",
            f"Here is what we found in {selected_policy}."
        )
        render_ai_result(result)