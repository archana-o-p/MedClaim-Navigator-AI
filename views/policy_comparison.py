# views/policy_comparison.py

import html

import streamlit as st

from views.common import render_ai_result


# ----------------------------------------------------------------------
# ICONS (inline SVG, monochrome line icons matching AI Assistant & Policies)
# ----------------------------------------------------------------------
_SVG = (
    '<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" '
    'stroke="currentColor" stroke-width="1.75" stroke-linecap="round" '
    'stroke-linejoin="round">{p}</svg>'
)

_ICON_COMPARE = _SVG.format(
    s=20,
    p='<path d="M18 20V10M12 20V4M6 20v-6"/>'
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
_ICON_EDIT = _SVG.format(
    s=18,
    p='<path d="M12 20h9"/>'
      '<path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/>'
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

    /* Override Streamlit Internal Theme Tokens (Kills Default Red #ff4b4b) */
    --primary-color: #1c1c1c !important;
    --background-color: #212121 !important;
    --secondary-background-color: #2a2a2a !important;
    --text-color: #ececec !important;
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
.mc-pc-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    padding: 0.25rem 0 1.15rem 0;
    margin-bottom: 1.5rem;
    border-bottom: 1px solid var(--gpt-border);
}
.mc-pc-header-left {
    display: flex;
    align-items: center;
    gap: 12px;
}
.mc-pc-header-icon {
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
.mc-pc-title {
    font-size: 1.15rem;
    font-weight: 600;
    color: #ffffff !important;
    letter-spacing: -0.015em;
    line-height: 1.25;
}
.mc-pc-sub {
    font-size: 0.82rem;
    color: var(--gpt-muted) !important;
    margin-top: 2px;
    line-height: 1.45;
}

/* ---------- Section Headings ---------- */
.mc-pc-sec {
    margin: 1.5rem 0 0.75rem 0;
}
.mc-pc-sec-title {
    font-size: 0.96rem;
    font-weight: 600;
    color: #ffffff !important;
    line-height: 1.25;
}
.mc-pc-sec-sub {
    font-size: 0.8rem;
    color: var(--gpt-muted) !important;
    margin-top: 2px;
}

/* ---------- Empty / Not Ready State ---------- */
.mc-pc-state {
    text-align: center;
    background: #262626;
    border: 1px solid var(--gpt-border);
    border-radius: 16px;
    padding: 44px 28px;
    margin-top: 24px;
}
.mc-pc-state-icon {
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
.mc-pc-state-title {
    font-size: 1.06rem;
    font-weight: 600;
    color: #ffffff !important;
    margin-bottom: 6px;
}
.mc-pc-state-text {
    font-size: 0.86rem;
    color: var(--gpt-muted) !important;
    line-height: 1.6;
    max-width: 420px;
    margin: 0 auto;
}
.mc-pc-state-text b {
    color: #ffffff !important;
    font-weight: 600;
}

/* ---------- Dark Multiselect (Eliminates Red Tags & White Box) ---------- */
html body .stApp [data-testid="stMultiSelect"] {
    --primary-color: #1c1c1c !important;
    --secondary-background-color: #2a2a2a !important;
}
html body .stApp [data-testid="stMultiSelect"] label,
html body .stApp [data-testid="stMultiSelect"] label p {
    font-size: 0.78rem !important;
    font-weight: 500 !important;
    color: var(--gpt-muted) !important;
    margin-bottom: 6px !important;
}
html body .stApp [data-testid="stMultiSelect"] [data-baseweb="select"],
html body .stApp [data-testid="stMultiSelect"] [data-baseweb="select"] > div {
    background-color: var(--gpt-surface) !important;
    border-color: var(--gpt-border-strong) !important;
    border-radius: 12px !important;
}
html body .stApp [data-testid="stMultiSelect"] [data-baseweb="select"] > div {
    border: 1px solid var(--gpt-border-strong) !important;
    min-height: 46px !important;
    padding: 4px 8px !important;
    transition: border-color 0.15s ease, background-color 0.15s ease !important;
}
html body .stApp [data-testid="stMultiSelect"] [data-baseweb="select"] > div > div {
    background-color: transparent !important;
}
html body .stApp [data-testid="stMultiSelect"] [data-baseweb="select"] > div:hover,
html body .stApp [data-testid="stMultiSelect"] [data-baseweb="select"] > div:focus-within {
    background-color: var(--gpt-surface-2) !important;
    border-color: rgba(255, 255, 255, 0.28) !important;
}

/* Selected PDF Pills inside Multiselect */
html body .stApp [data-testid="stMultiSelect"] [data-baseweb="tag"],
html body .stApp [data-testid="stMultiSelect"] span[data-baseweb="tag"],
html body .stApp [data-testid="stMultiSelect"] div[data-baseweb="tag"],
html body .stApp [data-testid="stMultiSelect"] [role="button"][aria-label],
html body .stApp [data-baseweb="tag"] {
    background-color: #1c1c1c !important;
    background: #1c1c1c !important;
    border: 1px solid rgba(255, 255, 255, 0.18) !important;
    border-radius: 8px !important;
    color: #ececec !important;
}
html body .stApp [data-testid="stMultiSelect"] [data-baseweb="tag"] *,
html body .stApp [data-baseweb="tag"] > span,
html body .stApp [data-baseweb="tag"] span {
    background-color: transparent !important;
    color: #ececec !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
}
html body .stApp [data-testid="stMultiSelect"] [data-baseweb="tag"] svg,
html body .stApp [data-baseweb="tag"] svg,
html body .stApp [data-baseweb="tag"] [role="presentation"] svg {
    fill: var(--gpt-muted) !important;
    color: var(--gpt-muted) !important;
}
html body .stApp [data-baseweb="tag"] svg:hover {
    fill: #ffffff !important;
    color: #ffffff !important;
}
html body .stApp [data-testid="stMultiSelect"] input {
    background: transparent !important;
    color: #ffffff !important;
}
html body .stApp [data-testid="stMultiSelect"] svg {
    fill: var(--gpt-muted) !important;
}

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
[data-baseweb="popover"] li:hover {
    background-color: var(--gpt-surface-2) !important;
    color: #ffffff !important;
}

/* ---------- Selected Policies Grid ---------- */
.mc-pc-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
    gap: 10px;
    margin-top: 10px;
}
.mc-pc-card {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    background: #262626;
    border: 1px solid var(--gpt-border);
    border-radius: 12px;
    padding: 11px 14px;
    transition: border-color 0.15s ease, background 0.15s ease;
}
.mc-pc-card:hover {
    background: var(--gpt-surface);
    border-color: var(--gpt-border-strong);
}
.mc-pc-card-left {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
}
.mc-pc-pdf {
    width: 32px;
    height: 32px;
    border-radius: 8px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--gpt-accent-soft);
    border: 1px solid rgba(16, 163, 127, 0.3);
    color: var(--gpt-accent) !important;
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.04em;
}
.mc-pc-name {
    font-size: 0.85rem;
    font-weight: 500;
    color: #ffffff !important;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.mc-pc-tag {
    font-size: 0.72rem;
    font-weight: 600;
    color: var(--gpt-muted) !important;
    background: #1c1c1c;
    border: 1px solid var(--gpt-border);
    padding: 2px 9px;
    border-radius: 999px;
    flex-shrink: 0;
}

.mc-pc-hint {
    display: flex;
    align-items: center;
    gap: 10px;
    background: #262626;
    border: 1px solid var(--gpt-border);
    border-radius: 12px;
    padding: 12px 14px;
    font-size: 0.83rem;
    color: var(--gpt-muted) !important;
    margin-top: 8px;
}
.mc-pc-hint svg {
    color: var(--gpt-muted) !important;
    flex-shrink: 0;
}

/* ---------- Comparison Form Container ---------- */
[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #262626 !important;
    border: 1px solid var(--gpt-border) !important;
    border-radius: 16px !important;
    padding: 14px 16px 16px 16px !important;
    margin-bottom: 14px !important;
}

.mc-pc-form-head {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
}
.mc-pc-form-icon {
    width: 34px;
    height: 34px;
    border-radius: 9px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--gpt-surface);
    border: 1px solid var(--gpt-border-strong);
    color: #ffffff !important;
}
.mc-pc-form-title {
    font-size: 0.92rem;
    font-weight: 600;
    color: #ffffff !important;
}
.mc-pc-form-sub {
    font-size: 0.78rem;
    color: var(--gpt-muted) !important;
    margin-top: 1px;
}

.mc-pc-topics {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-bottom: 14px;
}
.mc-pc-topics span {
    font-size: 0.74rem;
    font-weight: 500;
    color: #d1d5db !important;
    background: #1e1e1e;
    border: 1px solid var(--gpt-border);
    padding: 4px 10px;
    border-radius: 999px;
}

/* ---------- Dark Text Area ---------- */
[data-testid="stTextArea"] label {
    display: none !important;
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

/* Markdown Tables inside Comparison Output */
table {
    width: 100% !important;
    border-collapse: collapse !important;
    background-color: #262626 !important;
    border-radius: 12px !important;
    overflow: hidden !important;
    border: 1px solid var(--gpt-border) !important;
    margin: 12px 0 !important;
}
th {
    background-color: #2f2f2f !important;
    color: #ffffff !important;
    font-size: 0.82rem !important;
    font-weight: 600 !important;
    text-align: left !important;
    padding: 10px 14px !important;
    border-bottom: 1px solid var(--gpt-border-strong) !important;
}
td {
    color: var(--gpt-text) !important;
    font-size: 0.85rem !important;
    padding: 10px 14px !important;
    border-bottom: 1px solid var(--gpt-border) !important;
    line-height: 1.55 !important;
}
tr:last-child td {
    border-bottom: none !important;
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
    <div class="mc-pc-sec">
        <div class="mc-pc-sec-title">{title}</div>
        <div class="mc-pc-sec-sub">{subtitle}</div>
    </div>
    """)


def render_policy_comparison(rag):

    # ------------------------------------------------------------------
    # THEME
    # ------------------------------------------------------------------
    _html(_CSS)

    # ------------------------------------------------------------------
    # HEADER
    # ------------------------------------------------------------------
    _html(f"""
    <div class="mc-pc-header">
        <div class="mc-pc-header-left">
            <div class="mc-pc-header-icon">{_ICON_COMPARE}</div>
            <div>
                <div class="mc-pc-title">Policy Comparison</div>
                <div class="mc-pc-sub">
                    Compare cover, limits, waiting periods and exclusions
                    across your uploaded policies.
                </div>
            </div>
        </div>
    </div>
    """)

    if rag is None:
        _html(f"""
        <div class="mc-pc-state">
            <div class="mc-pc-state-icon">{_ICON_SHIELD}</div>
            <div class="mc-pc-state-title">Your policies aren't ready yet</div>
            <div class="mc-pc-state-text">
                Go to <b>My Policies</b> and prepare your policies first.
            </div>
        </div>
        """)
        return

    # ------------------------------------------------------------------
    # LOAD INDEXED POLICIES
    # ------------------------------------------------------------------
    try:
        policy_names = rag.get_policy_names()

    except Exception as error:
        st.error(f"Unable to retrieve policies: {error}")
        return

    if len(policy_names) < 2:
        _html(f"""
        <div class="mc-pc-state">
            <div class="mc-pc-state-icon">{_ICON_DOC}</div>
            <div class="mc-pc-state-title">You need at least two policies</div>
            <div class="mc-pc-state-text">
                Upload two PDF policies under <b>My Policies</b> and
                prepare them to start comparing.
            </div>
        </div>
        """)
        return

    # ------------------------------------------------------------------
    # SELECT POLICIES
    # ------------------------------------------------------------------
    _section(
        "Select policies to compare",
        f"{len(policy_names)} policies are available. Select at least two."
    )

    selected_policies = st.multiselect(
        "Choose two or more policies",
        options=policy_names,
        default=policy_names[:2],
        key="comparison_selected_policies"
    )

    if selected_policies:
        cards = ""

        for index, policy in enumerate(selected_policies, start=1):
            cards += f"""
            <div class="mc-pc-card">
                <div class="mc-pc-card-left">
                    <div class="mc-pc-pdf">PDF</div>
                    <div class="mc-pc-name" title="{html.escape(str(policy))}">
                        {html.escape(str(policy))}
                    </div>
                </div>
                <div class="mc-pc-tag">#{index:02d}</div>
            </div>
            """

        _html(f'<div class="mc-pc-grid">{cards}</div>')

    else:
        _html(f"""
        <div class="mc-pc-hint">
            {_ICON_INFO}
            <span>Select at least two policies to compare.</span>
        </div>
        """)

    # ------------------------------------------------------------------
    # COMPARISON REQUEST
    # ------------------------------------------------------------------
    _section(
        "What would you like to compare?",
        "Use the suggested request or write your own."
    )

    with st.container(border=True):

        _html(f"""
        <div class="mc-pc-form-head">
            <div class="mc-pc-form-icon">{_ICON_EDIT}</div>
            <div>
                <div class="mc-pc-form-title">Your comparison request</div>
                <div class="mc-pc-form-sub">
                    The suggested request covers these topics:
                </div>
            </div>
        </div>
        <div class="mc-pc-topics">
            <span>Sum insured</span>
            <span>Waiting periods</span>
            <span>Room rent limits</span>
            <span>Co-payment</span>
            <span>Deductible</span>
            <span>Exclusions</span>
            <span>Restoration</span>
            <span>No claim bonus</span>
        </div>
        """)

        question = st.text_area(
            "What would you like to compare?",
            value=(
                "Compare the selected policies based on sum insured, "
                "waiting periods, room rent limits, co-payment, deductible, "
                "exclusions, restoration benefits, no claim bonus "
                "and important conditions. Explain the differences "
                "objectively without recommending a winner."
            ),
            height=140,
            key="comparison_question"
        )

    # ------------------------------------------------------------------
    # CLEAR OLD RESULT WHEN SELECTION OR QUESTION CHANGES
    # ------------------------------------------------------------------
    comparison_signature = (
        tuple(selected_policies),
        question.strip()
    )

    previous_signature = st.session_state.get(
        "comparison_result_signature"
    )

    if previous_signature != comparison_signature:
        st.session_state.pop("comparison_result", None)
        st.session_state.comparison_result_signature = comparison_signature

    # ------------------------------------------------------------------
    # RUN COMPARISON
    # ------------------------------------------------------------------
    if st.button(
        "Compare Policies",
        type="primary",
        use_container_width=True
    ):

        if len(selected_policies) < 2:
            st.warning("Please select at least two policies.")
            return

        if not question.strip():
            st.warning("Please enter a comparison question.")
            return

        with st.spinner("Comparing selected policy documents..."):

            try:
                result = rag.compare_policies(
                    question.strip(),
                    policy_names=selected_policies
                )

                st.session_state.comparison_result = result
                st.session_state.comparison_result_signature = (
                    comparison_signature
                )

            except Exception as error:
                st.error(f"Policy comparison failed: {error}")
                return

    # ------------------------------------------------------------------
    # DISPLAY RESULT
    # ------------------------------------------------------------------
    result = st.session_state.get("comparison_result")

    if result:
        _section(
            "Your comparison",
            "Here is how your selected policies compare."
        )

        render_ai_result(result)