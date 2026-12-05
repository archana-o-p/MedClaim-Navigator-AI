import base64
import html
from pathlib import Path

import streamlit as st

from src.utils import get_uploaded_policies


# ----------------------------------------------------------------------
# OPTIONAL REAL PHOTO
# Put a family photo at  assets/family.jpg  (or .jpeg / .png / .webp)
# in your project root and it will be used automatically.
# If no photo is found, a built-in family illustration is shown instead.
# ----------------------------------------------------------------------
ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
PHOTO_FILES = {
    "family.jpg": "image/jpeg",
    "family.jpeg": "image/jpeg",
    "family.png": "image/png",
    "family.webp": "image/webp",
}


# ----------------------------------------------------------------------
# ICONS (inline SVG, monochrome line icons)
# ----------------------------------------------------------------------
def _ico(paths: str, size: int = 20) -> str:
    return (
        f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" '
        f'stroke="currentColor" stroke-width="1.7" stroke-linecap="round" '
        f'stroke-linejoin="round">{paths}</svg>'
    )


_P_FOLDER = '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>'
_P_SHIELD = '<path d="M12 3l7 3v5c0 4.5-3 8.2-7 10-4-1.8-7-5.5-7-10V6l7-3z"/><path d="M9 12l2 2 4-4"/>'
_P_CHAT = '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/>'
_P_DOC = '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h4"/>'
_P_CLOCK = '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'
_P_BAN = '<circle cx="12" cy="12" r="9"/><path d="M5.6 5.6l12.8 12.8"/>'
_P_CHECK = '<path d="M5 12l4.5 4.5L19 7"/>'
_P_CHECK_CIRCLE = '<circle cx="12" cy="12" r="9"/><path d="M8.5 12.5l2.5 2.5 4.5-5"/>'
_P_LAYERS = '<path d="M12 3l9 5-9 5-9-5 9-5z"/><path d="M3 13l9 5 9-5"/>'


# ----------------------------------------------------------------------
# THEME
# ----------------------------------------------------------------------
_CSS = """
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
    --mc-accent-soft: rgba(79, 140, 255, .12);
    --mc-ok: #34c28b;
    --mc-warn: #f0b45c;
}

/* ---------- Canvas ---------- */
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
section.main {
    background: var(--mc-bg) !important;
}
[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stAppDeployButton"], .stDeployButton,
[data-testid="stMainMenu"], #MainMenu, footer { display: none !important; }

[data-testid="stMainBlockContainer"], .block-container {
    max-width: 1000px !important;
    padding-top: 2.2rem !important;
    padding-bottom: 4rem !important;
}
:is([data-testid="stMain"], section.main) :is(p, li, label, span, div) {
    color: var(--mc-text);
}
[data-stale="true"], [data-stale="true"] * { opacity: 1 !important; transition: none !important; }
[data-testid="stAlert"] {
    background: var(--mc-surface-2) !important; border: 1px solid var(--mc-border-strong) !important;
    border-radius: 10px !important;
}
[data-testid="stAlert"] * { color: var(--mc-text) !important; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {
    color: var(--mc-muted) !important; font-size: .78rem !important;
}
[data-testid="stCaptionContainer"] {
    text-align: center; margin-top: 26px; padding-top: 16px; border-top: 1px solid var(--mc-border);
}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {
    background: var(--mc-sidebar) !important;
    border-right: 1px solid var(--mc-border) !important;
}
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

/* ---------- Hero ---------- */
.dash-hero {
    display: grid; grid-template-columns: 1.25fr .75fr; align-items: center; gap: 24px;
    background: linear-gradient(135deg, #1e2025 0%, #1a1b1e 60%, #17181a 100%);
    border: 1px solid var(--mc-border); border-radius: 18px; padding: 34px 36px;
}
.dash-eyebrow {
    font-size: .7rem; font-weight: 600; letter-spacing: .12em;
    color: var(--mc-accent) !important; margin-bottom: 10px;
}
.dash-hero h1 {
    font-size: 1.85rem !important; font-weight: 650 !important; line-height: 1.2 !important;
    letter-spacing: -.02em; color: #fff !important; margin: 0 0 12px !important; padding: 0 !important;
}
.dash-hero p {
    font-size: .93rem; line-height: 1.65; color: var(--mc-text-2) !important;
    margin: 0 0 20px; max-width: 520px;
}
.dash-chips { display: flex; flex-wrap: wrap; gap: 8px; }
.chip {
    display: inline-flex; align-items: center; gap: 7px;
    font-size: .76rem; font-weight: 500; color: var(--mc-text-2) !important;
    background: var(--mc-surface); border: 1px solid var(--mc-border);
    border-radius: 999px; padding: 6px 12px;
}
.chip svg { stroke: var(--mc-muted); }
.chip-ok { color: #5fd9a8 !important; background: rgba(52, 194, 139, .10); border-color: rgba(52, 194, 139, .30); }
.chip-ok svg { stroke: #5fd9a8; }
.chip-wait { color: var(--mc-warn) !important; background: rgba(240, 180, 92, .10); border-color: rgba(240, 180, 92, .30); }
.chip-wait svg { stroke: var(--mc-warn); }
.dash-hero-visual { display: flex; justify-content: center; }
.dash-illustration svg { width: 100%; max-width: 280px; height: auto; display: block; }
.dash-photo {
    width: 100%; height: 220px; border-radius: 14px;
    background-size: cover; background-position: center; border: 1px solid var(--mc-border);
}
@media (max-width: 820px) {
    .dash-hero { grid-template-columns: 1fr; padding: 26px 22px; }
    .dash-hero-visual { display: none; }
}

/* ---------- Section titles ---------- */
.dash-section-title {
    font-size: .95rem; font-weight: 600; color: #fff !important;
    letter-spacing: -.005em; margin: 34px 0 14px;
}

/* ---------- Summary cards ---------- */
.dash-card {
    background: var(--mc-surface); border: 1px solid var(--mc-border);
    border-radius: 14px; padding: 18px 20px; min-height: 158px;
    transition: border-color .15s;
}
.dash-card:hover { border-color: var(--mc-border-strong); }
.dash-card-icon {
    width: 38px; height: 38px; border-radius: 10px; margin-bottom: 14px;
    display: flex; align-items: center; justify-content: center; border: 1px solid transparent;
}
.dash-card-icon.tone-blue { background: rgba(79, 140, 255, .12); border-color: rgba(79, 140, 255, .28); color: #6ea1ff !important; }
.dash-card-icon.tone-teal { background: rgba(45, 212, 191, .10); border-color: rgba(45, 212, 191, .28); color: #4fe0cc !important; }
.dash-card-icon.tone-violet { background: rgba(167, 139, 250, .12); border-color: rgba(167, 139, 250, .30); color: #b69dfb !important; }
.dash-card-label { font-size: .78rem; font-weight: 500; color: var(--mc-muted) !important; }
.dash-card-value { font-size: 1.55rem; font-weight: 650; color: #fff !important; letter-spacing: -.02em; margin: 2px 0 4px; }
.dash-card-hint { font-size: .78rem; color: var(--mc-muted) !important; line-height: 1.45; }

/* ---------- Progress steps ---------- */
.dash-steps { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }
.dash-step {
    display: flex; align-items: flex-start; gap: 14px;
    background: var(--mc-surface); border: 1px solid var(--mc-border);
    border-radius: 14px; padding: 16px 18px;
}
.dash-step-mark {
    flex: none; width: 28px; height: 28px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: .8rem; font-weight: 600; color: var(--mc-muted) !important;
    border: 1px solid var(--mc-border-strong); background: var(--mc-bg);
}
.dash-step.done { border-color: rgba(52, 194, 139, .30); }
.dash-step.done .dash-step-mark {
    background: rgba(52, 194, 139, .14); border-color: rgba(52, 194, 139, .45); color: #5fd9a8 !important;
}
.dash-step-title { font-size: .9rem; font-weight: 600; color: #fff !important; }
.dash-step-text { font-size: .79rem; color: var(--mc-muted) !important; margin-top: 3px; line-height: 1.45; }
@media (max-width: 820px) { .dash-steps { grid-template-columns: 1fr; } }

/* ---------- Banner ---------- */
.dash-banner {
    display: flex; align-items: flex-start; gap: 12px; margin-top: 14px;
    border-radius: 12px; padding: 14px 18px; font-size: .88rem; line-height: 1.55;
    border: 1px solid var(--mc-border); background: var(--mc-surface);
}
.dash-banner > span { flex: none; display: flex; margin-top: 2px; }
.dash-banner div { color: var(--mc-text-2) !important; }
.dash-banner b { color: #fff !important; font-weight: 600; }
.dash-banner i { color: var(--mc-text) !important; font-style: normal; font-weight: 500; }
.dash-banner.ok { background: rgba(52, 194, 139, .07); border-color: rgba(52, 194, 139, .28); }
.dash-banner.ok > span { color: #5fd9a8 !important; }
.dash-banner.wait { background: rgba(240, 180, 92, .07); border-color: rgba(240, 180, 92, .28); }
.dash-banner.wait > span { color: var(--mc-warn) !important; }

/* ---------- Policies ---------- */
.dash-policy-list { display: flex; flex-direction: column; gap: 8px; }
.dash-policy {
    display: flex; align-items: center; gap: 14px;
    background: var(--mc-surface); border: 1px solid var(--mc-border);
    border-radius: 12px; padding: 12px 16px; transition: border-color .15s, background .15s;
}
.dash-policy:hover { border-color: var(--mc-border-strong); background: var(--mc-surface-2); }
.dash-policy-icon {
    flex: none; font-size: .66rem; font-weight: 700; letter-spacing: .04em;
    color: #f48b8b !important; background: rgba(244, 139, 139, .12);
    border: 1px solid rgba(244, 139, 139, .28); border-radius: 8px; padding: 6px 8px;
}
.dash-policy-name {
    flex: 1; min-width: 0; font-size: .88rem; font-weight: 500; color: var(--mc-text) !important;
    overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}
.dash-policy-tag {
    flex: none; font-size: .72rem; color: var(--mc-muted) !important;
    border: 1px solid var(--mc-border-strong); border-radius: 999px; padding: 3px 10px;
}

.dash-empty {
    text-align: center; border: 1px dashed var(--mc-border-strong);
    border-radius: 14px; padding: 36px 24px; background: var(--mc-surface);
}
.dash-empty-icon {
    width: 46px; height: 46px; border-radius: 12px; margin: 0 auto 14px;
    display: flex; align-items: center; justify-content: center;
    background: var(--mc-surface-2); border: 1px solid var(--mc-border-strong); color: var(--mc-muted) !important;
}
.dash-empty-title { font-size: 1rem; font-weight: 600; color: #fff !important; margin-bottom: 4px; }
.dash-empty-text { font-size: .86rem; color: var(--mc-muted) !important; line-height: 1.55; }
.dash-empty-text b { color: var(--mc-text) !important; font-weight: 600; }

/* ---------- Tips ---------- */
.dash-tip {
    display: flex; align-items: flex-start; gap: 14px; min-height: 108px;
    background: var(--mc-surface); border: 1px solid var(--mc-border);
    border-radius: 14px; padding: 16px 18px;
}
.dash-tip-icon {
    flex: none; width: 34px; height: 34px; border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    background: var(--mc-surface-2); border: 1px solid var(--mc-border-strong); color: var(--mc-text-2) !important;
}
.dash-tip-title { font-size: .88rem; font-weight: 600; color: #fff !important; margin-bottom: 3px; }
.dash-tip-text { font-size: .79rem; color: var(--mc-muted) !important; line-height: 1.5; }

/* ---------- Overrides: win over any older light-theme .dash-* rules ---------- */
.dash-hero {
    background: linear-gradient(135deg, #1e2025 0%, #1a1b1e 60%, #17181a 100%) !important;
    border: 1px solid var(--mc-border) !important; box-shadow: none !important;
}
.dash-card, .dash-step, .dash-policy, .dash-tip {
    background: var(--mc-surface) !important; border: 1px solid var(--mc-border) !important;
    box-shadow: none !important;
}
.dash-card:hover, .dash-policy:hover { border-color: var(--mc-border-strong) !important; }
.dash-policy:hover { background: var(--mc-surface-2) !important; }
.dash-step.done { border-color: rgba(52, 194, 139, .30) !important; }
.dash-step::before, .dash-step::after { display: none !important; }
.dash-step-mark {
    background: var(--mc-bg) !important; border: 1px solid var(--mc-border-strong) !important;
    box-shadow: none !important;
}
.dash-step.done .dash-step-mark {
    background: rgba(52, 194, 139, .14) !important; border-color: rgba(52, 194, 139, .45) !important;
}
.dash-empty {
    background: var(--mc-surface) !important; border: 1px dashed var(--mc-border-strong) !important;
    box-shadow: none !important;
}
.dash-banner {
    background: var(--mc-surface) !important; border: 1px solid var(--mc-border) !important;
    box-shadow: none !important;
}
.dash-banner.ok { background: rgba(52, 194, 139, .07) !important; border-color: rgba(52, 194, 139, .28) !important; }
.dash-banner.wait { background: rgba(240, 180, 92, .07) !important; border-color: rgba(240, 180, 92, .28) !important; }
.chip {
    background: var(--mc-surface) !important; border: 1px solid var(--mc-border) !important;
    box-shadow: none !important;
}
.chip-ok { background: rgba(52, 194, 139, .10) !important; border-color: rgba(52, 194, 139, .30) !important; }
.chip-wait { background: rgba(240, 180, 92, .10) !important; border-color: rgba(240, 180, 92, .30) !important; }
.dash-card-icon.tone-blue { background: rgba(79, 140, 255, .12) !important; border-color: rgba(79, 140, 255, .28) !important; }
.dash-card-icon.tone-teal { background: rgba(45, 212, 191, .10) !important; border-color: rgba(45, 212, 191, .28) !important; }
.dash-card-icon.tone-violet { background: rgba(167, 139, 250, .12) !important; border-color: rgba(167, 139, 250, .30) !important; }
.dash-tip-icon, .dash-empty-icon {
    background: var(--mc-surface-2) !important; border: 1px solid var(--mc-border-strong) !important;
}
.dash-policy-icon { background: rgba(244, 139, 139, .12) !important; border: 1px solid rgba(244, 139, 139, .28) !important; }
.dash-policy-tag { background: transparent !important; border: 1px solid var(--mc-border-strong) !important; }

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


FAMILY_SVG = """
<svg viewBox="0 0 360 290" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Protected family">
  <defs>
    <linearGradient id="shieldG" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#4F8CFF" stop-opacity="0.16"/>
      <stop offset="1" stop-color="#2DD4BF" stop-opacity="0.16"/>
    </linearGradient>
  </defs>
  <path d="M180 14L62 58v78c0 74 48 124 118 152 70-28 118-78 118-152V58L180 14z"
        fill="url(#shieldG)" stroke="#4F8CFF" stroke-opacity="0.45" stroke-width="2"/>
  <ellipse cx="180" cy="262" rx="112" ry="9" fill="#000000" opacity="0.35"/>

  <!-- mother -->
  <path d="M112 136h44l16 100h-76z" fill="#2563EB"/>
  <rect x="123" y="228" width="12" height="28" rx="6" fill="#F1C9A5"/>
  <rect x="147" y="228" width="12" height="28" rx="6" fill="#F1C9A5"/>
  <circle cx="134" cy="106" r="22" fill="#F1C9A5"/>
  <path d="M112 106c0-16 10-26 24-26s22 10 22 24c-8-4-18-9-26-17-4 9-12 16-20 19z" fill="#3B2A20"/>

  <!-- father -->
  <rect x="204" y="130" width="52" height="72" rx="14" fill="#0891B2"/>
  <rect x="208" y="196" width="18" height="60" rx="8" fill="#1E3A8A"/>
  <rect x="234" y="196" width="18" height="60" rx="8" fill="#1E3A8A"/>
  <circle cx="230" cy="102" r="23" fill="#E2B28C"/>
  <path d="M207 100c2-14 12-22 24-22s20 8 22 20c-10-3-20-6-26-12-6 8-12 12-20 14z" fill="#1F2937"/>

  <!-- daughter -->
  <path d="M168 190h34l10 56h-54z" fill="#F59E0B"/>
  <rect x="175" y="242" width="9" height="16" rx="4" fill="#F1C9A5"/>
  <rect x="190" y="242" width="9" height="16" rx="4" fill="#F1C9A5"/>
  <circle cx="185" cy="170" r="15" fill="#F1C9A5"/>
  <path d="M170 168c0-10 7-17 16-17s15 6 15 14c-7-2-13-5-17-10-3 6-8 10-14 13z" fill="#5B3A29"/>

  <!-- son -->
  <rect x="268" y="196" width="34" height="40" rx="10" fill="#22C55E"/>
  <rect x="272" y="232" width="11" height="24" rx="5" fill="#1E3A8A"/>
  <rect x="287" y="232" width="11" height="24" rx="5" fill="#1E3A8A"/>
  <circle cx="285" cy="176" r="14" fill="#E2B28C"/>
  <path d="M271 174c1-9 7-14 14-14s13 5 14 12c-7-1-12-3-16-7-3 5-7 8-12 9z" fill="#1F2937"/>

  <!-- heart badge -->
  <circle cx="300" cy="62" r="20" fill="#1F2023" stroke="#3A3B41" stroke-width="2"/>
  <path d="M300 73s-12-7-12-15c0-5 6-8 9-4 1 1 3 2 3 2s2-1 3-2c3-4 9-1 9 4 0 8-12 15-12 15z" fill="#EF4444"/>
</svg>
"""


@st.cache_data(show_spinner=False)
def _load_photo(path_str: str, mtime: float, mime: str) -> str:
    data = base64.b64encode(Path(path_str).read_bytes()).decode("ascii")
    return f"data:{mime};base64,{data}"


def _hero_visual() -> str:
    for filename, mime in PHOTO_FILES.items():
        path = ASSETS_DIR / filename
        if path.exists():
            try:
                uri = _load_photo(str(path), path.stat().st_mtime, mime)
                return (
                    f'<div class="dash-photo" '
                    f'style="background-image:url({uri})"></div>'
                )
            except Exception:
                break
    return f'<div class="dash-illustration">{FAMILY_SVG}</div>'


def render_dashboard():

    # ------------------------------------------------------------------
    # THEME
    # ------------------------------------------------------------------
    _html(_CSS)

    # ------------------------------------------------------------------
    # DATA (unchanged logic)
    # ------------------------------------------------------------------
    try:
        policies = get_uploaded_policies()
    except Exception as error:
        st.error(f"Unable to load policies: {error}")
        policies = []

    st.session_state.uploaded_policies = policies

    vector_store = st.session_state.get("vector_store")

    rag_engine = st.session_state.get("rag_engine")

    user = st.session_state.get("user") or {}
    name_parts = (user.get("full_name") or "").split()
    first_name = name_parts[0] if name_parts else "there"

    policy_count = len(policies)
    kb_ready = bool(vector_store)
    ai_active = bool(rag_engine)

    # ------------------------------------------------------------------
    # HERO WITH FAMILY VISUAL
    # ------------------------------------------------------------------
    count_text = (
        f"{policy_count} {'policy' if policy_count == 1 else 'policies'} uploaded"
    )
    status_chip = (
        f'<span class="chip chip-ok">{_ico(_P_CHECK, 14)} '
        f'Ready to answer your questions</span>'
        if kb_ready
        else f'<span class="chip chip-wait">{_ico(_P_CLOCK, 14)} '
             f'Almost there</span>'
    )

    _html(f"""
    <div class="dash-hero">
        <div class="dash-hero-text">
            <div class="dash-eyebrow">YOUR DASHBOARD</div>
            <h1>Welcome back, {html.escape(first_name)}</h1>
            <p>
                Keep your family's health insurance organised in one place.
                Understand your cover, review your policies and be
                ready when you need to make a claim.
            </p>
            <div class="dash-chips">
                <span class="chip">{_ico(_P_DOC, 14)} {count_text}</span>
                {status_chip}
            </div>
        </div>
        <div class="dash-hero-visual">{_hero_visual()}</div>
    </div>
    """)

    # ------------------------------------------------------------------
    # SUMMARY CARDS
    # ------------------------------------------------------------------
    _html('<div class="dash-section-title">Your summary</div>')

    metrics = [
        (
            _ico(_P_FOLDER), "tone-blue", "Uploaded Policies",
            policy_count,
            "Documents in your account"
        ),
        (
            _ico(_P_SHIELD), "tone-teal", "Policy Knowledge",
            "Ready" if kb_ready else "Not ready",
            "Your policies are searchable" if kb_ready
            else "Process a policy to get started"
        ),
        (
            _ico(_P_CHAT), "tone-violet", "AI Assistant",
            "Active" if ai_active else "Pending",
            "Ask questions about your cover" if ai_active
            else "Available once your policies are ready"
        ),
    ]

    for column, metric in zip(st.columns(3), metrics):

        with column:

            _html(f"""
            <div class="dash-card">
                <div class="dash-card-icon {metric[1]}">{metric[0]}</div>
                <div class="dash-card-label">{metric[2]}</div>
                <div class="dash-card-value">{metric[3]}</div>
                <div class="dash-card-hint">{metric[4]}</div>
            </div>
            """)

    # ------------------------------------------------------------------
    # READINESS CHECKLIST
    # ------------------------------------------------------------------
    _html('<div class="dash-section-title">Your progress</div>')

    steps = [
        ("Upload your policy", "Add your health insurance PDF", policy_count > 0),
        ("Prepare your policy", "We organise it so it can be searched", kb_ready),
        ("Ask & compare", "Get answers and compare plans", ai_active),
    ]

    step_html = ""
    for number, (title, text, done) in enumerate(steps, start=1):
        step_html += f"""
        <div class="dash-step {'done' if done else ''}">
            <div class="dash-step-mark">{_ico(_P_CHECK, 15) if done else number}</div>
            <div>
                <div class="dash-step-title">{title}</div>
                <div class="dash-step-text">{text}</div>
            </div>
        </div>
        """

    _html(f'<div class="dash-steps">{step_html}</div>')

    if kb_ready:

        _html(f"""
        <div class="dash-banner ok">
            <span>{_ico(_P_CHECK_CIRCLE, 18)}</span>
            <div>
                <b>You're all set.</b>
                Your policies are ready. Head to the AI Assistant to ask
                questions about your cover.
            </div>
        </div>
        """)

    else:

        _html(f"""
        <div class="dash-banner wait">
            <span>{_ico(_P_CLOCK, 18)}</span>
            <div>
                <b>One more step.</b>
                Upload your policy and get it ready from
                <i>My Policies</i> to start asking questions.
            </div>
        </div>
        """)

    # ------------------------------------------------------------------
    # POLICIES
    # ------------------------------------------------------------------
    _html('<div class="dash-section-title">Your policies</div>')

    if policies:

        rows = ""
        for index, policy in enumerate(policies[:5], start=1):
            rows += f"""
            <div class="dash-policy">
                <div class="dash-policy-icon">PDF</div>
                <div class="dash-policy-name">{html.escape(str(policy.name))}</div>
                <div class="dash-policy-tag">Policy {index}</div>
            </div>
            """

        _html(f'<div class="dash-policy-list">{rows}</div>')

    else:

        _html(f"""
        <div class="dash-empty">
            <div class="dash-empty-icon">{_ico(_P_FOLDER, 22)}</div>
            <div class="dash-empty-title">No policies yet</div>
            <div class="dash-empty-text">
                Upload your first health insurance policy from
                <b>My Policies</b> to see it here.
            </div>
        </div>
        """)

    # ------------------------------------------------------------------
    # HELPFUL REMINDERS
    # ------------------------------------------------------------------
    _html('<div class="dash-section-title">Helpful reminders</div>')

    tips = [
        (_ico(_P_CLOCK, 18), "Check waiting periods",
         "Know how long you wait before certain treatments are covered."),
        (_ico(_P_BAN, 18), "Review exclusions",
         "Understand what your policy does not cover before you need it."),
        (_ico(_P_LAYERS, 18), "Keep documents ready",
         "Bills, reports and ID make claims faster and smoother."),
    ]

    for column, (icon, title, text) in zip(st.columns(3), tips):

        with column:

            _html(f"""
            <div class="dash-tip">
                <div class="dash-tip-icon">{icon}</div>
                <div>
                    <div class="dash-tip-title">{title}</div>
                    <div class="dash-tip-text">{text}</div>
                </div>
            </div>
            """)

    st.caption(
        "Always verify important coverage and claim conditions "
        "with your insurance provider."
    )