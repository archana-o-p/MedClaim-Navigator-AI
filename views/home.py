import html

import streamlit as st


def navigate(page):
    st.session_state.current_page = page
    st.rerun()


def _ico(paths: str, size: int = 20) -> str:
    return (
        f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" '
        f'stroke="currentColor" stroke-width="1.75" stroke-linecap="round" '
        f'stroke-linejoin="round">{paths}</svg>'
    )


_P_FOLDER = '<path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/>'
_P_CHAT = '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/>'
_P_COMPARE = '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>'
_P_SEARCH = '<circle cx="11" cy="11" r="7"/><path d="M21 21l-4.3-4.3"/>'
_P_CLAIM = (
    '<rect x="8" y="2" width="8" height="4" rx="1"/>'
    '<path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6'
    'a2 2 0 0 1 2-2h2"/><path d="M9 13l2 2 4-4"/>'
)
_P_DASH = '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/>'
_P_SHIELD = '<path d="M12 3l7 3v5c0 4.5-3 8.2-7 10-4-1.8-7-5.5-7-10V6l7-3z"/><path d="M9 12l2 2 4-4"/>'
_P_LOCK = '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>'
_P_DOC = '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/>'
_P_CHECK = '<path d="M5 12l4.5 4.5L19 7"/>'
_P_CHECK_CIRCLE = '<circle cx="12" cy="12" r="9"/><path d="M8.5 12.5l2.5 2.5 4.5-5"/>'
_P_CLOCK = '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'


_HOME_CSS = """
<style>
:root {
    --mc-bg: #17181a;
    --mc-sidebar: #111214;
    --mc-surface: #1f2023;
    --mc-surface-2: #26272b;
    --mc-border: #2c2d32;
    --mc-border-strong: #3a3b41;
    --mc-text: #e6e7ea;
    --mc-text-2: #b4b6bd;
    --mc-muted: #8b8d95;
    --mc-accent: #4f8cff;
    --mc-accent-hover: #6a9fff;
    --mc-accent-soft: rgba(79, 140, 255, .12);
}

/* ---------- Canvas & Main Container Alignment ---------- */
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
section.main {
    background: var(--mc-bg) !important;
}
[data-testid="stHeader"] {
    background: transparent !important;
}
[data-testid="stAppDeployButton"], .stDeployButton,
[data-testid="stMainMenu"], #MainMenu, footer {
    display: none !important;
}
[data-testid="stMainBlockContainer"], .block-container {
    max-width: 1040px !important;
    padding-top: 2rem !important;
    padding-bottom: 3.5rem !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
}
:is([data-testid="stMain"], section.main) :is(p, li, label, span, div) {
    color: var(--mc-text);
}
[data-stale="true"], [data-stale="true"] * {
    opacity: 1 !important;
    transition: none !important;
}

/* ---------- Uniform Column Gaps & Equal-Height Columns ---------- */
[data-testid="stHorizontalBlock"] {
    gap: 16px !important;
    align-items: stretch !important;
    margin-bottom: 16px !important;
}
[data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
    display: flex !important;
    flex-direction: column !important;
}
[data-testid="stHorizontalBlock"] > [data-testid="stColumn"] > [data-testid="stVerticalBlock"] {
    flex: 1 !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: space-between !important;
}

/* ---------- Sidebar Alignment & Spacing Fix ---------- */
[data-testid="stSidebar"] {
    background: var(--mc-sidebar) !important;
    border-right: 1px solid var(--mc-border) !important;
    min-width: 268px !important;
    max-width: 268px !important;
}
[data-testid="stSidebarContent"],
[data-testid="stSidebar"] > div:first-child {
    padding: 1.25rem 0.95rem 1.5rem !important;
}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: 0.65rem !important;
}
[data-testid="stSidebar"] * {
    color: #c9cad0;
}

/* Sidebar Brand Header Alignment */
[data-testid="stSidebar"] .lp-brand {
    display: flex !important;
    align-items: center !important;
    gap: 11px !important;
    padding: 4px 6px 12px !important;
}
[data-testid="stSidebar"] .lp-brand-name,
[data-testid="stSidebar"] .lp-brand-name span,
[data-testid="stSidebar"] .lp-brand-name div {
    color: #ffffff !important;
    font-weight: 700 !important;
    font-size: 0.98rem !important;
    line-height: 1.2 !important;
}
[data-testid="stSidebar"] .lp-brand-name em {
    font-style: normal !important;
    color: #4f8cff !important;
}

/* Sidebar Profile / Status Cards */
[data-testid="stSidebar"] [class*="card"],
[data-testid="stSidebar"] [class*="profile"],
[data-testid="stSidebar"] [class*="user"],
[data-testid="stSidebar"] [class*="status"] {
    background: var(--mc-surface) !important;
    border: 1px solid var(--mc-border) !important;
    border-radius: 12px !important;
    padding: 12px 14px !important;
    margin: 2px 0 !important;
    box-shadow: none !important;
}
[data-testid="stSidebar"] :is([class*="card"], [class*="profile"], [class*="user"], [class*="status"])
:is([class*="card"], [class*="profile"], [class*="user"], [class*="status"]) {
    background: transparent !important;
    border: none !important;
    padding: 0 !important;
    box-shadow: none !important;
}

/* Sidebar Dividers */
[data-testid="stSidebar"] :is(hr, [class*="divider"], [class*="separator"]) {
    background: var(--mc-border) !important;
    border-color: var(--mc-border) !important;
    margin: 0.75rem 0 !important;
    opacity: 1 !important;
}

/* Sidebar "Main Menu" Label & Radio Container Separation */
[data-testid="stSidebar"] [data-testid="stRadio"] {
    margin-top: 8px !important;
    padding-top: 4px !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] > label {
    display: block !important;
    margin-bottom: 10px !important;
    padding-left: 6px !important;
    font-size: 0.72rem !important;
    font-weight: 650 !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
    color: var(--mc-muted) !important;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"]:has(+ [data-testid="stRadio"]) {
    margin-bottom: 8px !important;
    padding-bottom: 2px !important;
}

/* Sidebar Navigation Radio Group */
[data-testid="stSidebar"] [role="radiogroup"] {
    display: flex !important;
    flex-direction: column !important;
    gap: 6px !important;
    width: 100% !important;
    margin-top: 4px !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label {
    display: flex !important;
    align-items: center !important;
    width: 100% !important;
    min-height: 40px !important;
    margin: 0 !important;
    background: transparent !important;
    border: 1px solid transparent !important;
    border-radius: 10px !important;
    padding: 8px 12px !important;
    box-sizing: border-box !important;
    box-shadow: none !important;
    transition: background .15s, border-color .15s;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: var(--mc-surface) !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: var(--mc-surface-2) !important;
    border-color: var(--mc-border-strong) !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) * {
    color: #fff !important;
    font-weight: 600 !important;
}
[data-testid="stSidebar"] [data-baseweb="radio"] > div:first-of-type,
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-of-type:not(:last-child) {
    display: none !important;
}

/* Sidebar Buttons (e.g., Logout / Quick Actions) */
[data-testid="stSidebar"] .stButton > button {
    width: 100% !important;
    min-height: 40px !important;
    border-radius: 10px !important;
    font-size: 0.85rem !important;
    margin-top: 6px !important;
}

/* ---------- Hero ---------- */
.hm-hero {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 32px;
    background:
        radial-gradient(ellipse 75% 110% at 95% 10%, rgba(79, 140, 255, .15), transparent 65%),
        #1c1d20 !important;
    border: 1px solid var(--mc-border) !important;
    border-radius: 18px;
    padding: 32px 34px;
    margin-bottom: 8px;
    box-shadow: none !important;
}
.hm-hero-text {
    flex: 1;
    min-width: 0;
    max-width: 540px;
}
.hm-eyebrow {
    font-size: .7rem;
    font-weight: 600;
    letter-spacing: .12em;
    color: var(--mc-accent) !important;
    margin-bottom: 10px;
}
.hm-hero-text h1 {
    font-size: 1.9rem !important;
    font-weight: 650 !important;
    letter-spacing: -.02em !important;
    line-height: 1.2 !important;
    color: #fff !important;
    margin: 0 0 12px !important;
    padding: 0 !important;
}
.hm-hero-text p {
    font-size: .93rem;
    line-height: 1.65;
    color: var(--mc-text-2) !important;
    margin: 0 0 20px !important;
}
.hm-chips {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
}
.hm-chip {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    font-size: .76rem;
    font-weight: 500;
    color: var(--mc-text-2) !important;
    background: var(--mc-surface) !important;
    border: 1px solid var(--mc-border) !important;
    border-radius: 999px;
    padding: 6px 13px;
}
.hm-chip svg { stroke: var(--mc-muted); }
.hm-chip-ok {
    color: #5fd9a8 !important;
    background: rgba(52, 194, 139, .10) !important;
    border-color: rgba(52, 194, 139, .30) !important;
}
.hm-chip-ok svg { stroke: #5fd9a8; }
.hm-chip-wait {
    color: #f0b45c !important;
    background: rgba(240, 180, 92, .10) !important;
    border-color: rgba(240, 180, 92, .30) !important;
}
.hm-chip-wait svg { stroke: #f0b45c; }

.hm-hero-visual {
    flex: none;
    width: 268px;
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
}
.hm-float-main {
    width: 100%;
    background: var(--mc-bg);
    border: 1px solid var(--mc-border-strong);
    border-radius: 14px;
    padding: 18px;
    box-shadow: 0 16px 38px rgba(0, 0, 0, .38);
}
.hm-float-head {
    display: flex;
    align-items: center;
    gap: 11px;
    margin-bottom: 10px;
}
.hm-float-shield {
    width: 36px;
    height: 36px;
    border-radius: 10px;
    flex: none;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--mc-accent-soft);
    border: 1px solid rgba(79, 140, 255, .30);
    color: var(--mc-accent) !important;
}
.hm-float-title {
    font-size: .85rem;
    font-weight: 600;
    color: #fff !important;
}
.hm-float-sub {
    font-size: .73rem;
    color: var(--mc-muted) !important;
}
.hm-bar {
    height: 7px;
    background: var(--mc-surface-2);
    border-radius: 999px;
    overflow: hidden;
    margin-top: 9px;
}
.hm-bar i {
    display: block;
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, #4f8cff, #2dd4bf);
}
.hm-float-badge {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    font-size: .74rem;
    font-weight: 600;
    color: #5fd9a8 !important;
    background: rgba(52, 194, 139, .10);
    border: 1px solid rgba(52, 194, 139, .28);
    border-radius: 999px;
    padding: 5px 12px;
}
.hm-float-badge svg { stroke: #5fd9a8; }
@media (max-width: 820px) {
    .hm-hero { flex-direction: column; align-items: flex-start; padding: 24px; }
    .hm-hero-visual { width: 100%; }
}

/* ---------- Section Titles ---------- */
.hm-section-title {
    font-size: .98rem;
    font-weight: 650;
    letter-spacing: -.01em;
    color: #fff !important;
    margin: 30px 0 14px;
    line-height: 1.3;
}

/* ---------- Stat Cards (Strictly Equal Height) ---------- */
.hm-stat {
    display: flex;
    align-items: center;
    gap: 15px;
    height: 86px;
    background: var(--mc-surface) !important;
    border: 1px solid var(--mc-border) !important;
    border-radius: 14px;
    padding: 18px 20px;
    box-shadow: none !important;
}
.hm-stat-icon, .hm-action-icon {
    width: 42px;
    height: 42px;
    border-radius: 11px;
    flex: none;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 1px solid transparent;
}
:is(.hm-stat-icon, .hm-action-icon).tone-blue { background: rgba(79, 140, 255, .12) !important; border-color: rgba(79, 140, 255, .28) !important; color: #6ea1ff !important; }
:is(.hm-stat-icon, .hm-action-icon).tone-teal { background: rgba(45, 212, 191, .10) !important; border-color: rgba(45, 212, 191, .28) !important; color: #4fe0cc !important; }
:is(.hm-stat-icon, .hm-action-icon).tone-violet { background: rgba(167, 139, 250, .12) !important; border-color: rgba(167, 139, 250, .30) !important; color: #b69dfb !important; }
:is(.hm-stat-icon, .hm-action-icon).tone-amber { background: rgba(240, 180, 92, .10) !important; border-color: rgba(240, 180, 92, .28) !important; color: #f0b45c !important; }
:is(.hm-stat-icon, .hm-action-icon).tone-rose { background: rgba(244, 114, 182, .10) !important; border-color: rgba(244, 114, 182, .28) !important; color: #f472b6 !important; }
:is(.hm-stat-icon, .hm-action-icon).tone-green { background: rgba(74, 222, 128, .10) !important; border-color: rgba(74, 222, 128, .28) !important; color: #4ade80 !important; }
.hm-stat-value {
    font-size: 1.25rem;
    font-weight: 650;
    color: #fff !important;
    line-height: 1.2;
}
.hm-stat-label {
    font-size: .8rem;
    color: var(--mc-muted) !important;
    margin-top: 3px;
}

/* ---------- Action Cards (Equal Height + Bottom-Aligned Buttons) ---------- */
[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: var(--mc-border) !important;
    border-radius: 14px !important;
    height: 100% !important;
}
[data-testid="stVerticalBlockBorderWrapper"]:has(.hm-action):not(:has([data-testid="stVerticalBlockBorderWrapper"])) {
    background: var(--mc-surface) !important;
    padding: 16px 16px 14px !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: space-between !important;
    transition: border-color .15s;
}
[data-testid="stVerticalBlockBorderWrapper"]:has(.hm-action):not(:has([data-testid="stVerticalBlockBorderWrapper"])):hover {
    border-color: var(--mc-border-strong) !important;
}
[data-testid="stVerticalBlockBorderWrapper"]:has(.hm-action) > div > [data-testid="stVerticalBlock"] {
    height: 100% !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: space-between !important;
    gap: 14px !important;
}
.hm-action {
    min-height: 134px;
    display: flex;
    flex-direction: column;
}
.hm-action-icon {
    margin-bottom: 14px;
}
.hm-action h3 {
    font-size: .98rem !important;
    font-weight: 600 !important;
    color: #fff !important;
    margin: 0 0 6px !important;
    padding: 0 !important;
    line-height: 1.3 !important;
}
.hm-action p {
    font-size: .83rem;
    line-height: 1.55;
    color: var(--mc-muted) !important;
    margin: 0 !important;
}

/* ---------- Buttons ---------- */
.stButton > button:not([kind="primary"]) {
    background: var(--mc-surface-2) !important;
    color: var(--mc-text) !important;
    border: 1px solid var(--mc-border-strong) !important;
    border-radius: 10px !important;
    min-height: 40px;
    font-size: .85rem;
    font-weight: 550;
    box-shadow: none !important;
    transition: background .15s, border-color .15s;
}
.stButton > button:not([kind="primary"]) p {
    color: var(--mc-text) !important;
}
.stButton > button:not([kind="primary"]):hover {
    background: var(--mc-accent) !important;
    border-color: var(--mc-accent) !important;
}
.stButton > button:not([kind="primary"]):hover p {
    color: #fff !important;
}
.stButton > button[kind="primary"],
.stButton > button[data-testid="stBaseButton-primary"] {
    background: var(--mc-accent) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
    min-height: 44px;
    font-size: .88rem;
    font-weight: 600;
    box-shadow: 0 6px 18px rgba(79, 140, 255, .22) !important;
    transition: background .15s;
}
.stButton > button[kind="primary"] p {
    color: #fff !important;
}
.stButton > button[kind="primary"]:hover {
    background: var(--mc-accent-hover) !important;
}
.stButton > button:focus {
    outline: none !important;
}

/* ---------- Getting Started Steps (Aligned 3-Column Grid) ---------- */
.hm-steps {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 16px;
    align-items: stretch;
}
@media (max-width: 780px) {
    .hm-steps { grid-template-columns: 1fr; }
}
.hm-step {
    display: flex;
    align-items: flex-start;
    gap: 14px;
    background: var(--mc-surface) !important;
    border: 1px solid var(--mc-border) !important;
    border-radius: 14px;
    padding: 18px 18px;
    box-shadow: none !important;
}
.hm-step.done {
    border-color: rgba(52, 194, 139, .30) !important;
}
.hm-step-mark {
    width: 28px;
    height: 28px;
    border-radius: 50%;
    flex: none;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: .8rem;
    font-weight: 600;
    color: var(--mc-muted) !important;
    background: var(--mc-bg) !important;
    border: 1px solid var(--mc-border-strong) !important;
}
.hm-step.done .hm-step-mark {
    background: rgba(52, 194, 139, .14) !important;
    border-color: rgba(52, 194, 139, .45) !important;
    color: #5fd9a8 !important;
}
.hm-step-title {
    font-size: .9rem;
    font-weight: 600;
    color: #fff !important;
    line-height: 1.3;
}
.hm-step-text {
    font-size: .79rem;
    color: var(--mc-muted) !important;
    margin-top: 4px;
    line-height: 1.45;
}

/* ---------- Status Banners ---------- */
.hm-banner {
    display: flex;
    align-items: center;
    gap: 13px;
    margin: 16px 0 14px;
    border-radius: 12px;
    padding: 15px 18px;
    font-size: .88rem;
    line-height: 1.5;
    background: var(--mc-surface) !important;
    border: 1px solid var(--mc-border) !important;
}
.hm-banner > span {
    flex: none;
    display: flex;
}
.hm-banner div {
    color: var(--mc-text-2) !important;
}
.hm-banner b {
    color: #fff !important;
    font-weight: 600;
    margin-right: 4px;
}
.hm-banner.info {
    background: rgba(79, 140, 255, .08) !important;
    border-color: rgba(79, 140, 255, .30) !important;
}
.hm-banner.info > span { color: #6ea1ff !important; }
.hm-banner.wait {
    background: rgba(240, 180, 92, .08) !important;
    border-color: rgba(240, 180, 92, .30) !important;
}
.hm-banner.wait > span { color: #f0b45c !important; }
.hm-banner.ok {
    background: rgba(52, 194, 139, .08) !important;
    border-color: rgba(52, 194, 139, .28) !important;
}
.hm-banner.ok > span { color: #5fd9a8 !important; }

/* ---------- Caption ---------- */
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {
    color: var(--mc-muted) !important;
    font-size: .78rem !important;
}
[data-testid="stCaptionContainer"] {
    text-align: center;
    margin-top: 28px;
    padding-top: 16px;
    border-top: 1px solid var(--mc-border);
}

/* ---------- Scrollbar ---------- */
::-webkit-scrollbar { width: 10px; height: 10px; }
::-webkit-scrollbar-thumb { background: #34353b; border-radius: 8px; border: 2px solid var(--mc-bg); }
::-webkit-scrollbar-track { background: transparent; }
</style>
"""


def _html(markup: str):
    """Render HTML without Streamlit turning indented lines into code blocks."""
    cleaned = " ".join(line.strip() for line in markup.splitlines())
    st.markdown(cleaned, unsafe_allow_html=True)


def render_home():
    _html(_HOME_CSS)

    user = st.session_state.user

    policies = st.session_state.get("uploaded_policies", [])
    vector_store = st.session_state.get("vector_store")

    first_name = user["full_name"].split()[0]

    # ------------------------------------------------------------------
    # HERO
    # ------------------------------------------------------------------
    policy_count = len(policies)
    count_text = (
        f"{policy_count} {'policy' if policy_count == 1 else 'policies'} uploaded"
    )
    status_chip = (
        f'<span class="hm-chip hm-chip-ok">{_ico(_P_CHECK, 14)} '
        f'Ready to answer your questions</span>'
        if vector_store
        else f'<span class="hm-chip hm-chip-wait">{_ico(_P_CLOCK, 14)} '
             f'Setting up your workspace</span>'
    )

    _html(f"""
    <div class="hm-hero">
        <div class="hm-hero-text">
            <div class="hm-eyebrow">YOUR HEALTH INSURANCE WORKSPACE</div>
            <h1>Hi, {html.escape(first_name)}</h1>
            <p>
                Welcome to MedClaim Navigator AI. Understand your insurance
                policies, compare benefits and get assistance with
                claim documentation.
            </p>
            <div class="hm-chips">
                <span class="hm-chip">{_ico(_P_DOC, 14)} {count_text}</span>
                {status_chip}
            </div>
        </div>

        <div class="hm-hero-visual">
            <div class="hm-float-main">
                <div class="hm-float-head">
                    <div class="hm-float-shield">{_ico(_P_SHIELD, 18)}</div>
                    <div>
                        <div class="hm-float-title">Coverage at a glance</div>
                        <div class="hm-float-sub">Your policies, simplified</div>
                    </div>
                </div>
                <div class="hm-bar"><i style="width:82%"></i></div>
                <div class="hm-bar"><i style="width:64%"></i></div>
                <div class="hm-bar"><i style="width:48%"></i></div>
            </div>
            <div class="hm-float-badge">{_ico(_P_CHECK, 13)} Claims ready</div>
        </div>
    </div>
    """)

    # ------------------------------------------------------------------
    # OVERVIEW
    # ------------------------------------------------------------------
    _html('<div class="hm-section-title">Your workspace overview</div>')

    c1, c2, c3 = st.columns(3)

    with c1:
        _html(f"""
        <div class="hm-stat">
            <div class="hm-stat-icon tone-blue">{_ico(_P_FOLDER)}</div>
            <div>
                <div class="hm-stat-value">{len(policies)}</div>
                <div class="hm-stat-label">Uploaded Policies</div>
            </div>
        </div>
        """)

    with c2:
        _html(f"""
        <div class="hm-stat">
            <div class="hm-stat-icon tone-teal">{_ico(_P_SHIELD)}</div>
            <div>
                <div class="hm-stat-value">{"Ready" if vector_store else "Pending"}</div>
                <div class="hm-stat-label">Policy Assistant</div>
            </div>
        </div>
        """)

    with c3:
        _html(f"""
        <div class="hm-stat">
            <div class="hm-stat-icon tone-violet">{_ico(_P_LOCK)}</div>
            <div>
                <div class="hm-stat-value">Private</div>
                <div class="hm-stat-label">Processed on your system</div>
            </div>
        </div>
        """)

    # ------------------------------------------------------------------
    # ACTION CARDS
    # ------------------------------------------------------------------
    _html('<div class="hm-section-title">What would you like to do today?</div>')

    cards = [
        (
            _ico(_P_FOLDER),
            "Manage My Policies",
            "Upload and manage your insurance policy PDFs.",
            "My Policies"
        ),
        (
            _ico(_P_CHAT),
            "Ask AI Assistant",
            "Ask questions about coverage and policy conditions.",
            "AI Assistant"
        ),
        (
            _ico(_P_COMPARE),
            "Compare Policies",
            "Understand differences between insurance plans.",
            "Policy Comparison"
        ),
        (
            _ico(_P_SEARCH),
            "Analyse a Policy",
            "Explore exclusions, waiting periods and benefits.",
            "Policy Analysis"
        ),
        (
            _ico(_P_CLAIM),
            "Claim Assistance",
            "Generate claim document checklists.",
            "Claim Assistance"
        ),
        (
            _ico(_P_DASH),
            "View Dashboard",
            "View your policy and knowledge-base overview.",
            "Dashboard"
        )
    ]

    tones = ["tone-blue", "tone-teal", "tone-violet",
             "tone-amber", "tone-rose", "tone-green"]

    for start in range(0, len(cards), 3):

        columns = st.columns(3)

        for offset, (column, card) in enumerate(zip(
            columns,
            cards[start:start + 3]
        )):

            with column:

                with st.container(border=True):

                    _html(f"""
                    <div class="hm-action">
                        <div class="hm-action-icon {tones[start + offset]}">{card[0]}</div>
                        <h3>{card[1]}</h3>
                        <p>{card[2]}</p>
                    </div>
                    """)

                    if st.button(
                        f"Open {card[1]} →",
                        key=f"home_{card[3]}",
                        use_container_width=True
                    ):
                        navigate(card[3])

    # ------------------------------------------------------------------
    # GETTING STARTED
    # ------------------------------------------------------------------
    _html('<div class="hm-section-title">Getting started</div>')

    steps = [
        ("Upload your policy", "Add your health insurance PDF", len(policies) > 0),
        ("Prepare your policy", "We organise it so it can be searched", bool(vector_store)),
        ("Ask, compare & claim", "Get answers and claim checklists", bool(vector_store)),
    ]

    step_html = ""
    for number, (title, text, done) in enumerate(steps, start=1):
        step_html += f"""
        <div class="hm-step {'done' if done else ''}">
            <div class="hm-step-mark">{_ico(_P_CHECK, 15) if done else number}</div>
            <div>
                <div class="hm-step-title">{title}</div>
                <div class="hm-step-text">{text}</div>
            </div>
        </div>
        """

    _html(f'<div class="hm-steps">{step_html}</div>')

    if not policies:

        _html(f"""
        <div class="hm-banner info">
            <span>{_ico(_P_DOC, 18)}</span>
            <div>
                <b>You haven't uploaded any policies yet.</b>
                Upload your first insurance PDF to begin.
            </div>
        </div>
        """)

        if st.button("Upload Your First Policy", type="primary"):
            navigate("My Policies")

    elif not vector_store:

        _html(f"""
        <div class="hm-banner wait">
            <span>{_ico(_P_CLOCK, 18)}</span>
            <div>
                <b>One more step.</b>
                Your policies are uploaded, but they haven't been
                prepared for questions yet.
            </div>
        </div>
        """)

        if st.button("Build Knowledge Base", type="primary"):
            navigate("My Policies")

    else:

        _html(f"""
        <div class="hm-banner ok">
            <span>{_ico(_P_CHECK_CIRCLE, 18)}</span>
            <div>
                <b>You're all set.</b>
                Your policy documents are ready. Ask the AI Assistant
                about your cover anytime.
            </div>
        </div>
        """)

    st.caption(
        "Always verify important coverage and claim conditions "
        "with your insurance provider."
    )