# views/profile.py

import html

import streamlit as st


def _ico(paths: str, size: int = 20) -> str:
    return (
        f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" '
        f'stroke="currentColor" stroke-width="1.75" stroke-linecap="round" '
        f'stroke-linejoin="round">{paths}</svg>'
    )


_P_MAIL = '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>'
_P_USER = '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>'
_P_INFO = '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>'
_P_FOLDER = '<path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/>'
_P_CHECK_CIRCLE = '<circle cx="12" cy="12" r="9"/><path d="M8.5 12.5l2.5 2.5 4.5-5"/>'
_P_LOCK = '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>'
_P_SHIELD = '<path d="M12 3l7 3v5c0 4.5-3 8.2-7 10-4-1.8-7-5.5-7-10V6l7-3z"/><path d="M9 12l2 2 4-4"/>'


# All class names use the new "pr-" prefix so older light-theme rules in a
# global stylesheet (".pf-*") can no longer override this page.
_CSS = """
<style>
:root {
    color-scheme: dark;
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
    --mc-accent-soft: rgba(79, 140, 255, .12);
}

/* ---------- Canvas ---------- */
html, body, .stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stBottom"],
section.main { background: var(--mc-bg) !important; }
[data-testid="stHeader"], [data-testid="stToolbar"] { background: transparent !important; }
[data-testid="stAppDeployButton"], .stDeployButton,
[data-testid="stMainMenu"], #MainMenu, footer { display: none !important; }
[data-testid="stMainBlockContainer"], .block-container {
    max-width: 860px !important;
    padding-top: 2.2rem !important;
    padding-bottom: 4rem !important;
}
:is([data-testid="stMain"], section.main) :is(p, li, label, span, div) { color: var(--mc-text); }
[data-stale="true"], [data-stale="true"] * { opacity: 1 !important; transition: none !important; }
[data-testid="stHorizontalBlock"] { gap: 1rem; }

/* ---------- Sidebar (same as every other page) ---------- */
[data-testid="stSidebar"], [data-testid="stSidebar"] > div {
    background: var(--mc-sidebar) !important;
}
[data-testid="stSidebar"] { border-right: 1px solid var(--mc-border) !important; }
[data-testid="stSidebar"] * { color: #c9cad0; }
[data-testid="stSidebar"] [class*="card"],
[data-testid="stSidebar"] [class*="profile"],
[data-testid="stSidebar"] [class*="user"],
[data-testid="stSidebar"] [class*="status"] {
    background: var(--mc-surface) !important;
    border: 1px solid var(--mc-border) !important;
    box-shadow: none !important;
}
[data-testid="stSidebar"] :is([class*="card"], [class*="profile"], [class*="user"], [class*="status"])
:is([class*="card"], [class*="profile"], [class*="user"], [class*="status"]) {
    background: transparent !important; border: none !important; box-shadow: none !important;
}
[data-testid="stSidebar"] :is(hr, [class*="divider"], [class*="separator"]) {
    background: var(--mc-border) !important; border-color: var(--mc-border) !important;
    opacity: 1 !important;
}
[data-testid="stSidebar"] [role="radiogroup"] { gap: 2px; }
[data-testid="stSidebar"] [role="radiogroup"] label {
    background: transparent !important; border: 1px solid transparent !important;
    border-radius: 10px !important; padding: 9px 12px !important;
    box-shadow: none !important; transition: background .15s;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background: var(--mc-surface) !important; }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: var(--mc-surface-2) !important; border-color: var(--mc-border-strong) !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) * {
    color: #fff !important; font-weight: 600;
}
[data-testid="stSidebar"] [data-baseweb="radio"] > div:first-of-type,
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-of-type:not(:last-child) {
    display: none !important;
}
[data-testid="stSidebar"] .lp-brand-name,
[data-testid="stSidebar"] .lp-brand-name span,
[data-testid="stSidebar"] .lp-brand-name div { color: #ffffff !important; }
[data-testid="stSidebar"] .lp-brand-name em { font-style: normal !important; color: #4f8cff !important; }

/* ---------- Profile card ---------- */
.pr-hero {
    display: flex; align-items: center; gap: 20px;
    background: var(--mc-surface) !important; border: 1px solid var(--mc-border) !important;
    border-top: 3px solid var(--mc-accent) !important;
    border-radius: 16px; padding: 26px 28px; box-shadow: none !important;
}
.pr-avatar {
    flex: none; width: 72px; height: 72px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.45rem; font-weight: 650; color: #fff !important;
    background: linear-gradient(135deg, #4f8cff, #2563eb) !important;
}
.pr-hero-info { flex: 1; min-width: 0; }
.pr-eyebrow { font-size: .68rem; font-weight: 600; letter-spacing: .12em; color: var(--mc-accent) !important; margin-bottom: 6px; }
.pr-hero-info h1 {
    font-size: 1.55rem !important; font-weight: 650 !important; letter-spacing: -.02em !important;
    line-height: 1.2 !important; color: #fff !important; margin: 0 0 8px !important; padding: 0 !important;
    overflow-wrap: anywhere;
}
.pr-email { display: flex; align-items: center; gap: 8px; font-size: .88rem; color: var(--mc-text-2) !important; overflow-wrap: anywhere; }
.pr-email svg { stroke: var(--mc-muted); flex: none; }
.pr-badge {
    flex: none; display: inline-flex; align-items: center; gap: 8px;
    font-size: .76rem; font-weight: 500; color: #5fd9a8 !important;
    background: rgba(52, 194, 139, .10) !important; border: 1px solid rgba(52, 194, 139, .30) !important;
    border-radius: 999px; padding: 6px 13px;
}
.pr-badge i { width: 7px; height: 7px; border-radius: 50%; background: #34c28b; display: inline-block; }
@media (max-width: 700px) {
    .pr-hero { flex-wrap: wrap; padding: 22px 20px; }
}

/* ---------- Section headings ---------- */
.pr-section { margin: 34px 0 14px; }
.pr-section-title { font-size: .95rem; font-weight: 600; color: #fff !important; letter-spacing: -.005em; }
.pr-section-sub { font-size: .82rem; color: var(--mc-muted) !important; margin-top: 2px; }

/* ---------- Inputs (view-only) ---------- */
[data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label {
    color: var(--mc-text) !important; font-size: .83rem !important; font-weight: 500 !important;
}
div[data-baseweb="input"],
div[data-baseweb="base-input"],
[data-testid="stTextInputRootElement"] {
    background: var(--mc-surface) !important; opacity: 1 !important;
    border-color: var(--mc-border-strong) !important; border-radius: 10px !important;
}
div[data-baseweb="input"], [data-testid="stTextInputRootElement"] {
    border: 1px solid var(--mc-border-strong) !important;
}
div[data-baseweb="base-input"] { border: none !important; }
[data-testid="stTextInput"] input,
[data-testid="stTextInput"] input:disabled {
    background: transparent !important; color: #d7d8dd !important;
    -webkit-text-fill-color: #d7d8dd !important; opacity: 1 !important;
    font-size: .92rem; cursor: default;
}

/* ---------- Notices ---------- */
.pr-banner {
    display: flex; align-items: flex-start; gap: 12px; margin-top: 18px;
    background: rgba(79, 140, 255, .08) !important; border: 1px solid rgba(79, 140, 255, .28) !important;
    border-radius: 12px; padding: 14px 18px; font-size: .86rem; line-height: 1.55;
}
.pr-banner > span { flex: none; display: flex; margin-top: 2px; color: #6ea1ff !important; }
.pr-banner div { color: var(--mc-text-2) !important; }
.pr-banner b { color: #fff !important; font-weight: 600; }

/* ---------- Summary tiles ---------- */
.pr-tiles { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }
.pr-tile {
    display: flex; align-items: center; gap: 14px;
    background: var(--mc-surface) !important; border: 1px solid var(--mc-border) !important;
    border-radius: 14px; padding: 18px; box-shadow: none !important; min-height: 84px;
}
.pr-tile-icon {
    width: 40px; height: 40px; border-radius: 11px; flex: none;
    display: flex; align-items: center; justify-content: center; border: 1px solid transparent;
}
.pr-tile-icon.tone-blue { background: rgba(79, 140, 255, .12) !important; border-color: rgba(79, 140, 255, .28) !important; color: #6ea1ff !important; }
.pr-tile-icon.tone-green { background: rgba(74, 222, 128, .10) !important; border-color: rgba(74, 222, 128, .28) !important; color: #4ade80 !important; }
.pr-tile-icon.tone-violet { background: rgba(167, 139, 250, .12) !important; border-color: rgba(167, 139, 250, .30) !important; color: #b69dfb !important; }
.pr-tile-label { font-size: .78rem; color: var(--mc-muted) !important; }
.pr-tile-value { font-size: 1.15rem; font-weight: 650; color: #fff !important; margin-top: 1px; }
@media (max-width: 700px) { .pr-tiles { grid-template-columns: 1fr; } }

/* ---------- Privacy note ---------- */
.pr-privacy {
    margin-top: 14px; background: var(--mc-surface) !important; border: 1px solid var(--mc-border) !important;
    border-radius: 14px; padding: 18px 20px;
}
.pr-privacy-title { display: flex; align-items: center; gap: 9px; font-size: .9rem; font-weight: 600; color: #fff !important; margin-bottom: 6px; }
.pr-privacy-title svg { stroke: var(--mc-accent); flex: none; }
.pr-privacy-text { font-size: .83rem; line-height: 1.6; color: var(--mc-muted) !important; }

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


def _initials(full_name: str) -> str:
    parts = [p for p in (full_name or "").split() if p]
    if not parts:
        return "U"
    if len(parts) == 1:
        return parts[0][0].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def render_profile():

    _html(_CSS)

    user = st.session_state.get("user", {})

    full_name = user.get("full_name", "User")
    email = user.get("email", "Not available")

    policies = st.session_state.get("uploaded_policies", [])
    policy_count = len(policies)

    # ------------------------------------------------------------------
    # PROFILE HEADER
    # ------------------------------------------------------------------
    _html(f"""
    <div class="pr-hero">
        <div class="pr-avatar">{html.escape(_initials(full_name))}</div>
        <div class="pr-hero-info">
            <div class="pr-eyebrow">MY PROFILE</div>
            <h1>{html.escape(full_name)}</h1>
            <div class="pr-email">{_ico(_P_MAIL, 16)} {html.escape(email)}</div>
        </div>
        <div class="pr-badge"><i></i>Account active</div>
    </div>
    """)

    # ------------------------------------------------------------------
    # ACCOUNT INFORMATION
    # ------------------------------------------------------------------
    _html("""
    <div class="pr-section">
        <div class="pr-section-title">Account information</div>
        <div class="pr-section-sub">The details linked to your account</div>
    </div>
    """)

    field_left, field_right = st.columns(2)

    with field_left:
        st.text_input(
            "Full name",
            value=full_name,
            disabled=True
        )

    with field_right:
        st.text_input(
            "Email address",
            value=email,
            disabled=True
        )

    _html(f"""
    <div class="pr-banner">
        <span>{_ico(_P_INFO, 18)}</span>
        <div>
            Your profile is currently <b>view-only</b>.
            Editing your details will be available in a future update.
        </div>
    </div>
    """)

    # ------------------------------------------------------------------
    # ACCOUNT SUMMARY
    # ------------------------------------------------------------------
    _html("""
    <div class="pr-section">
        <div class="pr-section-title">Account summary</div>
        <div class="pr-section-sub">An overview of your workspace</div>
    </div>
    """)

    _html(f"""
    <div class="pr-tiles">
        <div class="pr-tile">
            <div class="pr-tile-icon tone-blue">{_ico(_P_FOLDER)}</div>
            <div>
                <div class="pr-tile-label">Uploaded policies</div>
                <div class="pr-tile-value">{policy_count}</div>
            </div>
        </div>
        <div class="pr-tile">
            <div class="pr-tile-icon tone-green">{_ico(_P_CHECK_CIRCLE)}</div>
            <div>
                <div class="pr-tile-label">Account status</div>
                <div class="pr-tile-value">Active</div>
            </div>
        </div>
        <div class="pr-tile">
            <div class="pr-tile-icon tone-violet">{_ico(_P_LOCK)}</div>
            <div>
                <div class="pr-tile-label">Privacy</div>
                <div class="pr-tile-value">Protected</div>
            </div>
        </div>
    </div>
    """)

    _html(f"""
    <div class="pr-privacy">
        <div class="pr-privacy-title">{_ico(_P_SHIELD, 17)} Your data stays yours</div>
        <div class="pr-privacy-text">
            Your policy documents are used only to help you
            understand your insurance cover.
        </div>
    </div>
    """)