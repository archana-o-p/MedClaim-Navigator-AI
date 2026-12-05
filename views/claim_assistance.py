# views/claim_assistance.py

import re
import streamlit as st

from views.common import render_ai_result


CLAIM_TYPES = [
    "Cashless Hospitalisation",
    "Reimbursement Claim",
    "Pre-Hospitalisation Expenses",
    "Post-Hospitalisation Expenses",
    "Daycare Treatment",
    "Emergency Hospitalisation",
    "Other"
]


# ----------------------------------------------------------------------
# ICONS (inline SVG, monochrome line icons matching AI Assistant & Policies)
# ----------------------------------------------------------------------
_SVG = (
    '<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" '
    'stroke="currentColor" stroke-width="1.75" stroke-linecap="round" '
    'stroke-linejoin="round">{p}</svg>'
)

_ICON_CLAIM = _SVG.format(
    s=20,
    p='<rect x="8" y="2" width="8" height="4" rx="1"/>'
      '<path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6'
      'a2 2 0 0 1 2-2h2"/><path d="M9 13l2 2 4-4"/>'
)
_ICON_EDIT = _SVG.format(
    s=18,
    p='<path d="M12 20h9"/>'
      '<path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/>'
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
_ICON_INFO = _SVG.format(
    s=16,
    p='<circle cx="12" cy="12" r="9"/><path d="M12 16v-4M12 8h.01"/>'
)


# ----------------------------------------------------------------------
# THEME (Isolated Dark Classes — Matched to ChatGPT-Style UI)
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

[data-stale="true"], [data-stale="true"] * {
    opacity: 1 !important;
    transition: none !important;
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
.mc-ca-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    padding: 0.25rem 0 1.15rem 0;
    margin-bottom: 1.5rem;
    border-bottom: 1px solid var(--gpt-border);
}
.mc-ca-header-left {
    display: flex;
    align-items: center;
    gap: 12px;
}
.mc-ca-header-icon {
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
.mc-ca-title {
    font-size: 1.15rem;
    font-weight: 600;
    color: #ffffff !important;
    letter-spacing: -0.015em;
    line-height: 1.25;
}
.mc-ca-sub {
    font-size: 0.82rem;
    color: var(--gpt-muted) !important;
    margin-top: 2px;
    line-height: 1.45;
}

/* ---------- Empty / Not Ready State ---------- */
.mc-ca-state {
    text-align: center;
    background: #262626;
    border: 1px solid var(--gpt-border);
    border-radius: 16px;
    padding: 44px 28px;
    margin-top: 24px;
}
.mc-ca-state-icon {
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
.mc-ca-state-title {
    font-size: 1.06rem;
    font-weight: 600;
    color: #ffffff !important;
    margin-bottom: 6px;
}
.mc-ca-state-text {
    font-size: 0.86rem;
    color: var(--gpt-muted) !important;
    line-height: 1.6;
    max-width: 420px;
    margin: 0 auto;
}
.mc-ca-state-text b {
    color: #ffffff !important;
    font-weight: 600;
}

/* ---------- 3-Step Flow Strip ---------- */
.mc-ca-flow {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
    margin-bottom: 0.5rem;
}
.mc-ca-flow-item {
    display: flex;
    align-items: center;
    gap: 11px;
    background: #262626;
    border: 1px solid var(--gpt-border);
    border-radius: 12px;
    padding: 11px 14px;
}
.mc-ca-flow-num {
    flex-shrink: 0;
    width: 24px;
    height: 24px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.74rem;
    font-weight: 600;
    color: var(--gpt-accent) !important;
    background: var(--gpt-accent-soft);
    border: 1px solid rgba(16, 163, 127, 0.3);
}
.mc-ca-flow-text {
    font-size: 0.81rem;
    line-height: 1.35;
    color: var(--gpt-text) !important;
    font-weight: 500;
}
@media (max-width: 700px) {
    .mc-ca-flow {
        grid-template-columns: 1fr;
    }
}

/* ---------- Section Headings ---------- */
.mc-ca-sec {
    margin: 1.5rem 0 0.75rem 0;
}
.mc-ca-sec-title {
    font-size: 0.96rem;
    font-weight: 600;
    color: #ffffff !important;
    line-height: 1.25;
}
.mc-ca-sec-sub {
    font-size: 0.8rem;
    color: var(--gpt-muted) !important;
    margin-top: 2px;
}

/* ---------- Claim Form Container ---------- */
[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #262626 !important;
    border: 1px solid var(--gpt-border) !important;
    border-radius: 16px !important;
    padding: 14px 16px 16px 16px !important;
    margin-bottom: 14px !important;
}

.mc-ca-form-head {
    display: flex;
    align-items: center;
    gap: 12px;
    padding-bottom: 12px;
    margin-bottom: 10px;
    border-bottom: 1px solid var(--gpt-border);
}
.mc-ca-form-icon {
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
.mc-ca-form-title {
    font-size: 0.92rem;
    font-weight: 600;
    color: #ffffff !important;
}
.mc-ca-form-sub {
    font-size: 0.78rem;
    color: var(--gpt-muted) !important;
    margin-top: 1px;
}

/* ---------- Inputs, Selectboxes & Textareas ---------- */
[data-testid="stHorizontalBlock"] {
    align-items: flex-start !important;
    gap: 0.85rem !important;
}

html body .stApp [data-testid="stWidgetLabel"] label,
html body .stApp [data-testid="stWidgetLabel"] p {
    font-size: 0.78rem !important;
    font-weight: 500 !important;
    color: var(--gpt-muted) !important;
    margin-bottom: 4px !important;
}

/* Selectbox */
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

/* Dropdown Popover */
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

/* Text Input & Text Area */
html body .stApp div[data-baseweb="input"],
html body .stApp div[data-baseweb="textarea"],
html body .stApp div[data-baseweb="base-input"] {
    background-color: #181818 !important;
    background: #181818 !important;
    border-radius: 12px !important;
}
html body .stApp div[data-baseweb="input"],
html body .stApp div[data-baseweb="textarea"] {
    border: 1px solid rgba(255, 255, 255, 0.2) !important;
    transition: border-color 0.15s ease !important;
}
html body .stApp div[data-baseweb="input"] {
    min-height: 44px !important;
}
html body .stApp div[data-baseweb="input"]:focus-within,
html body .stApp div[data-baseweb="textarea"]:focus-within {
    border-color: #10a37f !important;
    box-shadow: 0 0 0 2px rgba(16, 163, 127, 0.2) !important;
}

html body .stApp [data-testid="stTextInput"] input,
html body .stApp [data-testid="stTextArea"] textarea,
html body .stApp input[type="text"],
html body .stApp textarea {
    background-color: #181818 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    caret-color: #10a37f !important;
    font-size: 0.9rem !important;
    line-height: 1.6 !important;
    opacity: 1 !important;
}
html body .stApp [data-testid="stTextInput"] input::placeholder,
html body .stApp [data-testid="stTextArea"] textarea::placeholder,
html body .stApp input::placeholder,
html body .stApp textarea::placeholder {
    color: #8e8e93 !important;
    -webkit-text-fill-color: #8e8e93 !important;
    opacity: 1 !important;
}
[data-testid="InputInstructions"],
[data-testid="stTextAreaInstructions"] {
    color: var(--gpt-muted) !important;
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

/* ---------- Result Output, Alerts & Disclaimer ---------- */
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

.mc-ca-disclaimer {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    margin: 26px auto 0;
    padding-top: 16px;
    border-top: 1px solid var(--gpt-border);
    font-size: 0.78rem;
    color: var(--gpt-muted) !important;
    text-align: center;
    line-height: 1.5;
}
.mc-ca-disclaimer svg {
    color: var(--gpt-muted) !important;
    flex-shrink: 0;
}
.mc-ca-disclaimer div {
    color: var(--gpt-muted) !important;
}

hr {
    border-color: var(--gpt-border) !important;
    margin: 1.25rem 0 !important;
}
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


def _section(title: str, subtitle: str):
    _html(f"""
    <div class="mc-ca-sec">
        <div class="mc-ca-sec-title">{title}</div>
        <div class="mc-ca-sec-sub">{subtitle}</div>
    </div>
    """)


def _sanitize_ai_text(text: str) -> str:
    """Strip <think> blocks, leaked reasoning preambles, and repetition loops."""
    if not text:
        return text

    # 1. Remove explicit <think>...</think> blocks
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()

    # 2. If the model leaked step-by-step reasoning before the first ### heading, trim it
    if "### 1." in text:
        preamble = text[:text.index("### 1.")].strip()
        reasoning_markers = (
            "we are given", "steps:", "let's go through",
            "from the policy extracts", "however, note:"
        )
        if any(m in preamble.lower() for m in reasoning_markers):
            text = text[text.index("### 1."):].strip()

    # 3. Deduplicate repeated lines caused by small-LLM generation loops
    seen = set()
    cleaned_lines = []
    for line in text.splitlines():
        normalized = line.strip()
        if not normalized:
            cleaned_lines.append("")
            continue
        if len(normalized) > 35 and normalized in seen:
            continue
        seen.add(normalized)
        cleaned_lines.append(line)

    return "\n".join(cleaned_lines).strip()


def _clean_claim_result(result):
    """Apply sanitization whether result is a string or a dict containing answer/response."""
    if isinstance(result, str):
        return _sanitize_ai_text(result)
    if isinstance(result, dict):
        cleaned = dict(result)
        for key in ("answer", "response", "result", "content", "output"):
            if isinstance(cleaned.get(key), str):
                cleaned[key] = _sanitize_ai_text(cleaned[key])
        return cleaned
    return result


def render_claim_assistance(rag):

    # ------------------------------------------------------------------
    # THEME
    # ------------------------------------------------------------------
    _html(_CSS)

    # ------------------------------------------------------------------
    # HEADER
    # ------------------------------------------------------------------
    _html(f"""
    <div class="mc-ca-header">
        <div class="mc-ca-header-left">
            <div class="mc-ca-header-icon">{_ICON_CLAIM}</div>
            <div>
                <div class="mc-ca-title">Claim Assistance</div>
                <div class="mc-ca-sub">
                    Generate a health insurance claim document checklist
                    using your uploaded policy documents.
                </div>
            </div>
        </div>
    </div>
    """)

    if rag is None:

        _html(f"""
        <div class="mc-ca-state">
            <div class="mc-ca-state-icon">{_ICON_SHIELD}</div>
            <div class="mc-ca-state-title">Your policies aren't ready yet</div>
            <div class="mc-ca-state-text">
                Go to <b>My Policies</b> and prepare your policies first.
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
        <div class="mc-ca-state">
            <div class="mc-ca-state-icon">{_ICON_DOC}</div>
            <div class="mc-ca-state-title">No policies found</div>
            <div class="mc-ca-state-text">
                Upload and prepare a policy in <b>My Policies</b>
                before generating a claim checklist.
            </div>
        </div>
        """)
        return

    # ------------------------------------------------------------------
    # HOW IT WORKS
    # ------------------------------------------------------------------
    _html("""
    <div class="mc-ca-flow">
        <div class="mc-ca-flow-item">
            <span class="mc-ca-flow-num">1</span>
            <span class="mc-ca-flow-text">Tell us about your claim</span>
        </div>
        <div class="mc-ca-flow-item">
            <span class="mc-ca-flow-num">2</span>
            <span class="mc-ca-flow-text">We prepare your checklist</span>
        </div>
        <div class="mc-ca-flow-item">
            <span class="mc-ca-flow-num">3</span>
            <span class="mc-ca-flow-text">Confirm details with your insurer</span>
        </div>
    </div>
    """)

    # ------------------------------------------------------------------
    # SELECT POLICY
    # ------------------------------------------------------------------
    _section(
        "Select your policy",
        "Your checklist will use evidence from this policy only."
    )

    selected_policy = st.selectbox(
        "Choose the policy related to your claim",
        options=policy_names,
        key="claim_policy"
    )

    # ------------------------------------------------------------------
    # CLAIM DETAILS
    # ------------------------------------------------------------------
    _section(
        "Claim details",
        "The more detail you share, the better your checklist."
    )

    with st.container(border=True):

        _html(f"""
        <div class="mc-ca-form-head">
            <div class="mc-ca-form-icon">{_ICON_EDIT}</div>
            <div>
                <div class="mc-ca-form-title">About your claim</div>
                <div class="mc-ca-form-sub">Fields marked optional can be left blank</div>
            </div>
        </div>
        """)

        field_left, field_right = st.columns(2)

        with field_left:
            claim_type = st.selectbox(
                "Select claim type",
                CLAIM_TYPES,
                key="claim_type"
            )

        with field_right:
            hospital_name = st.text_input(
                "Hospital name (optional)",
                placeholder="Enter hospital name",
                key="claim_hospital"
            )

        claim_description = st.text_area(
            "Describe the treatment or claim situation",
            placeholder=(
                "Example: My father is scheduled for surgery. "
                "What documents should we prepare for a cashless claim?"
            ),
            height=150,
            key="claim_description"
        )

        additional_details = st.text_area(
            "Additional information (optional)",
            height=100,
            key="claim_additional_details"
        )

    # ------------------------------------------------------------------
    # CLEAR OLD RESULTS WHEN CLAIM DETAILS CHANGE
    # ------------------------------------------------------------------
    claim_signature = (
        selected_policy,
        claim_type,
        hospital_name.strip(),
        claim_description.strip(),
        additional_details.strip()
    )

    previous_signature = st.session_state.get(
        "claim_result_signature"
    )

    if previous_signature != claim_signature:
        st.session_state.pop("claim_result", None)
        st.session_state.claim_result_signature = claim_signature

    # ------------------------------------------------------------------
    # GENERATE CHECKLIST
    # ------------------------------------------------------------------
    if st.button(
        "Generate Claim Checklist",
        type="primary",
        use_container_width=True
    ):

        if not claim_description.strip():
            st.warning("Please describe the claim situation.")
            return

        question = f"""Selected policy: {selected_policy}
Claim type: {claim_type}
Hospital name: {hospital_name.strip() or "Not provided"}
Claim situation: {claim_description.strip()}
Additional information: {additional_details.strip() or "Not provided"}"""

        with st.spinner("Generating your claim checklist..."):

            try:
                raw_result = rag.generate_claim_checklist(
                    question,
                    source=selected_policy
                )
                result = _clean_claim_result(raw_result)

                st.session_state.claim_result = result
                st.session_state.claim_result_signature = claim_signature

            except Exception as error:
                st.error(f"Unable to generate checklist: {error}")
                return

    # ------------------------------------------------------------------
    # DISPLAY RESULT
    # ------------------------------------------------------------------
    result = st.session_state.get("claim_result")

    if result:
        _section(
            "Your claim checklist",
            "Prepare these before you submit your claim."
        )

        render_ai_result(result)

    # ------------------------------------------------------------------
    # DISCLAIMER
    # ------------------------------------------------------------------
    _html(f"""
    <div class="mc-ca-disclaimer">
        {_ICON_INFO}
        <div>
            This checklist is informational. Confirm actual document
            requirements with your insurer or TPA.
        </div>
    </div>
    """)