import streamlit as st


# ----------------------------------------------------------------------
# ICONS & PROFESSIONAL LOGO (inline SVG)
# ----------------------------------------------------------------------
def _ico(paths: str, size: int = 22) -> str:
    return (
        f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" '
        f'stroke="currentColor" stroke-width="1.75" stroke-linecap="round" '
        f'stroke-linejoin="round">{paths}</svg>'
    )


def _logo_svg(size: int = 40) -> str:
    """High-contrast MedClaim Navigator AI emblem engineered for dark surfaces."""
    uid = f"mc_{size}"
    return (
        f'<svg viewBox="0 0 44 44" width="{size}" height="{size}" fill="none" '
        f'xmlns="http://www.w3.org/2000/svg">'
        f'<defs>'
        f'<linearGradient id="{uid}_bg" x1="2" y1="2" x2="42" y2="42" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0%" stop-color="#222a3a"/>'
        f'<stop offset="100%" stop-color="#181e2c"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_stroke" x1="4" y1="4" x2="40" y2="40" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0%" stop-color="#7cb2ff"/>'
        f'<stop offset="55%" stop-color="#4f8cff"/>'
        f'<stop offset="100%" stop-color="#2dd4bf"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_shield" x1="12" y1="9" x2="32" y2="35" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0%" stop-color="#4f8cff" stop-opacity="0.32"/>'
        f'<stop offset="100%" stop-color="#2dd4bf" stop-opacity="0.14"/>'
        f'</linearGradient>'
        f'</defs>'
        # Elevated outer badge container so logo never blends into #17181a canvas
        f'<rect x="2" y="2" width="40" height="40" rx="12" fill="url(#{uid}_bg)" '
        f'stroke="url(#{uid}_stroke)" stroke-width="1.6"/>'
        # Inner shield body
        f'<path d="M22 8.5L33 13.1V21.4C33 28.4 28.3 33.9 22 36.1C15.7 33.9 11 28.4 11 21.4V13.1L22 8.5Z" '
        f'fill="url(#{uid}_shield)" stroke="#7cb2ff" stroke-width="1.8" stroke-linejoin="round"/>'
        # Crisp white medical cross
        f'<path d="M22 16.2V26.8M16.7 21.5H27.3" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/>'
        # Teal AI navigation spark node
        f'<circle cx="31.5" cy="12.5" r="3.2" fill="#2dd4bf" stroke="#181e2c" stroke-width="1.4"/>'
        f'</svg>'
    )


_P_CHAT = '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/>'
_P_COMPARE = '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>'
_P_SEARCH = '<circle cx="11" cy="11" r="7"/><path d="M21 21l-4.3-4.3"/>'
_P_CLAIM = (
    '<rect x="8" y="2" width="8" height="4" rx="1"/>'
    '<path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6'
    'a2 2 0 0 1 2-2h2"/><path d="M9 13l2 2 4-4"/>'
)
_P_CHECK = '<path d="M20 6L9 17l-5-5"/>'


# ----------------------------------------------------------------------
# THEME & ALIGNMENT CSS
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
    --mc-accent-hover: #6a9fff;
    --mc-accent-soft: rgba(79, 140, 255, .12);
    --mc-teal: #2dd4bf;
}

/* ---------- Canvas ---------- */
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
section.main {
    background:
        radial-gradient(ellipse 80% 42% at 50% -6%, rgba(79, 140, 255, 0.13), transparent 65%),
        var(--mc-bg) !important;
}
[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stAppDeployButton"], .stDeployButton,
[data-testid="stMainMenu"], #MainMenu, footer { display: none !important; }
[data-testid="stMainBlockContainer"], .block-container {
    max-width: 1060px !important;
    padding-top: 1.5rem !important;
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

/* ---------- Equal-Height Grid Columns ---------- */
[data-testid="stHorizontalBlock"] {
    gap: 16px !important;
    align-items: stretch !important;
}
[data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
    display: flex !important;
    flex-direction: column !important;
}
[data-testid="stHorizontalBlock"] > [data-testid="stColumn"] > [data-testid="stVerticalBlock"] {
    flex: 1 !important;
    display: flex !important;
    flex-direction: column !important;
}

/* ---------- Sidebar Alignment & Main Menu / Home Spacing ---------- */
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
[data-testid="stSidebar"] :is(hr, [class*="divider"], [class*="separator"]) {
    background: var(--mc-border) !important;
    border-color: var(--mc-border) !important;
    margin: 0.75rem 0 !important;
    opacity: 1 !important;
}

/* Fix overlap between "Main Menu" label and "Home" radio item */
[data-testid="stSidebar"] [data-testid="stRadio"] {
    margin-top: 10px !important;
    padding-top: 4px !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] > label {
    display: block !important;
    margin-bottom: 12px !important;
    padding-left: 8px !important;
    font-size: 0.72rem !important;
    font-weight: 650 !important;
    letter-spacing: 0.11em !important;
    text-transform: uppercase !important;
    color: var(--mc-muted) !important;
    line-height: 1.3 !important;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"]:has(+ [data-testid="stRadio"]) {
    margin-bottom: 10px !important;
    padding-left: 8px !important;
}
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
    color: #ffffff !important;
    font-weight: 600 !important;
}
[data-testid="stSidebar"] [data-baseweb="radio"] > div:first-of-type,
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-of-type:not(:last-child) {
    display: none !important;
}

/* ---------- Top Navigation Bar ---------- */
.lp-nav {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 0 18px;
    border-bottom: 1px solid var(--mc-border);
}
.lp-brand {
    display: flex;
    align-items: center;
    gap: 12px;
}
.lp-brand-text {
    display: flex;
    flex-direction: column;
    justify-content: center;
    line-height: 1.2;
}
.lp-brand-name {
    font-size: 1.06rem;
    font-weight: 700;
    color: #ffffff !important;
    letter-spacing: -0.015em;
}
.lp-brand-name em {
    font-style: normal;
    color: var(--mc-accent) !important;
}
.lp-brand-tag {
    font-size: 0.7rem;
    color: var(--mc-muted) !important;
    letter-spacing: 0.03em;
    margin-top: 2px;
}
.lp-nav-pill {
    font-size: 0.74rem;
    font-weight: 600;
    color: var(--mc-text-2) !important;
    background: var(--mc-surface);
    border: 1px solid var(--mc-border-strong);
    border-radius: 999px;
    padding: 6px 14px;
}

/* ---------- Centered Hero ---------- */
.lp-hero {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    max-width: 740px;
    margin: 0 auto;
    padding: 56px 16px 26px;
}
.lp-hero-emblem {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 10px;
    border-radius: 22px;
    background: linear-gradient(145deg, rgba(79, 140, 255, 0.16), rgba(45, 212, 191, 0.08));
    border: 1px solid rgba(124, 178, 255, 0.32);
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.45), 0 0 28px rgba(79, 140, 255, 0.16);
    margin-bottom: 22px;
}
.lp-badge {
    display: inline-flex;
    align-items: center;
    gap: 9px;
    font-size: 0.68rem;
    font-weight: 650;
    letter-spacing: 0.12em;
    color: var(--mc-text-2) !important;
    background: var(--mc-surface);
    border: 1px solid var(--mc-border-strong);
    border-radius: 999px;
    padding: 7px 16px;
    margin-bottom: 22px;
}
.lp-badge i {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--mc-teal);
    display: inline-block;
}
.lp-hero h1 {
    font-size: 2.9rem !important;
    font-weight: 750 !important;
    line-height: 1.13 !important;
    letter-spacing: -0.03em !important;
    color: #ffffff !important;
    margin: 0 0 18px !important;
    padding: 0 !important;
}
.lp-hero h1 span {
    display: block;
    color: var(--mc-accent) !important;
}
.lp-hero p {
    font-size: 1.03rem;
    line-height: 1.7;
    color: var(--mc-text-2) !important;
    max-width: 580px;
    margin: 0 auto !important;
}
@media (max-width: 700px) {
    .lp-hero { padding-top: 38px; }
    .lp-hero h1 { font-size: 2.05rem !important; }
}

/* ---------- Buttons ---------- */
.stButton > button[kind="primary"],
.stButton > button[data-testid="stBaseButton-primary"] {
    background: var(--mc-accent) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    min-height: 48px;
    font-size: 0.94rem;
    font-weight: 600;
    box-shadow: 0 8px 22px rgba(79, 140, 255, 0.28) !important;
    transition: background .15s;
}
.stButton > button[kind="primary"] p { color: #ffffff !important; }
.stButton > button[kind="primary"]:hover { background: var(--mc-accent-hover) !important; }
.stButton > button:not([kind="primary"]) {
    background: var(--mc-surface) !important;
    color: var(--mc-text) !important;
    border: 1px solid var(--mc-border-strong) !important;
    border-radius: 10px !important;
    min-height: 48px;
    font-size: 0.94rem;
    font-weight: 600;
    box-shadow: none !important;
    transition: background .15s;
}
.stButton > button:not([kind="primary"]) p { color: var(--mc-text) !important; }
.stButton > button:not([kind="primary"]):hover { background: var(--mc-surface-2) !important; }
.stButton > button:focus { outline: none !important; }

/* ---------- Value Highlights Strip ---------- */
.lp-highlights {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    align-items: center;
    gap: 12px 26px;
    margin: 30px auto 0;
    padding: 14px 22px;
    max-width: 740px;
    background: var(--mc-surface);
    border: 1px solid var(--mc-border);
    border-radius: 12px;
}
.lp-hl-item {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-size: 0.82rem;
    font-weight: 500;
    color: var(--mc-text-2) !important;
}
.lp-hl-item svg {
    color: var(--mc-teal) !important;
    flex: none;
}

/* ---------- Section Headings ---------- */
.lp-head {
    text-align: center;
    margin: 80px auto 32px;
    max-width: 600px;
}
.lp-eyebrow {
    font-size: 0.7rem;
    font-weight: 650;
    letter-spacing: 0.14em;
    color: var(--mc-accent) !important;
    margin-bottom: 10px;
}
.lp-head h2 {
    font-size: 1.72rem !important;
    font-weight: 650 !important;
    letter-spacing: -0.02em !important;
    line-height: 1.25 !important;
    color: #ffffff !important;
    margin: 0 0 10px !important;
    padding: 0 !important;
}
.lp-head p {
    font-size: 0.94rem;
    color: var(--mc-muted) !important;
    line-height: 1.6;
    margin: 0 !important;
}

/* ---------- Equal-Height Cards ---------- */
.lp-card {
    display: flex;
    flex-direction: column;
    height: 100%;
    min-height: 204px;
    background: var(--mc-surface) !important;
    border: 1px solid var(--mc-border) !important;
    border-radius: 14px;
    padding: 24px 22px;
    box-shadow: none !important;
    transition: border-color .15s;
}
.lp-card:hover {
    border-color: var(--mc-border-strong) !important;
}
.lp-card h3 {
    font-size: 0.98rem !important;
    font-weight: 620 !important;
    color: #ffffff !important;
    margin: 0 0 8px !important;
    padding: 0 !important;
    line-height: 1.3 !important;
}
.lp-card p {
    font-size: 0.84rem;
    line-height: 1.6;
    color: var(--mc-muted) !important;
    margin: 0 !important;
}
.lp-icon {
    width: 42px;
    height: 42px;
    border-radius: 11px;
    margin-bottom: 18px;
    flex: none;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 1px solid transparent;
}
.lp-icon.tone-blue { background: rgba(79, 140, 255, .12); border-color: rgba(79, 140, 255, .28); color: #6ea1ff !important; }
.lp-icon.tone-teal { background: rgba(45, 212, 191, .10); border-color: rgba(45, 212, 191, .28); color: #4fe0cc !important; }
.lp-icon.tone-violet { background: rgba(167, 139, 250, .12); border-color: rgba(167, 139, 250, .30); color: #b69dfb !important; }
.lp-icon.tone-amber { background: rgba(240, 180, 92, .10); border-color: rgba(240, 180, 92, .28); color: #f0b45c !important; }
.lp-step-num {
    display: inline-flex;
    align-self: flex-start;
    font-size: 0.8rem;
    font-weight: 650;
    letter-spacing: 0.04em;
    color: var(--mc-accent) !important;
    background: var(--mc-accent-soft);
    border: 1px solid rgba(79, 140, 255, .28);
    border-radius: 9px;
    padding: 5px 11px;
    margin-bottom: 18px;
}
.lp-card.lp-step {
    min-height: 172px;
}

/* ---------- Closing Banner ---------- */
.lp-cta {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    margin: 80px 0 0;
    padding: 46px 28px;
    background: radial-gradient(ellipse 70% 120% at 50% 0%, rgba(79, 140, 255, .15), transparent 70%), var(--mc-surface);
    border: 1px solid var(--mc-border-strong);
    border-radius: 18px;
}
.lp-cta-logo {
    margin-bottom: 16px;
    display: inline-flex;
}
.lp-cta h2 {
    font-size: 1.55rem !important;
    font-weight: 650 !important;
    letter-spacing: -0.02em !important;
    color: #ffffff !important;
    margin: 0 0 8px !important;
    padding: 0 !important;
}
.lp-cta p {
    font-size: 0.94rem;
    color: var(--mc-text-2) !important;
    margin: 0 !important;
}

/* ---------- Footer ---------- */
.lp-footer {
    text-align: center;
    margin-top: 56px;
    padding-top: 28px;
    border-top: 1px solid var(--mc-border);
}
.lp-footer .lp-brand {
    justify-content: center;
}
.lp-footer p {
    font-size: 0.82rem;
    color: var(--mc-muted) !important;
    line-height: 1.6;
    max-width: 520px;
    margin: 12px auto 8px !important;
}
.lp-footer-note {
    font-size: 0.76rem;
    color: var(--mc-muted) !important;
    margin-bottom: 4px;
}
.lp-footer-copy {
    font-size: 0.74rem;
    color: #6c6e76 !important;
}
</style>
"""


def _html(markup: str):
    """Render HTML safely in Streamlit."""
    cleaned = " ".join(line.strip() for line in markup.splitlines())
    st.markdown(cleaned, unsafe_allow_html=True)


def render_landing():
    # ------------------------------------------------------------------
    # THEME + TOP BAR WITH HIGH-CONTRAST LOGO
    # ------------------------------------------------------------------
    _html(_CSS)

    _html(f"""
    <div class="lp-nav">
        <div class="lp-brand">
            {_logo_svg(40)}
            <div class="lp-brand-text">
                <div class="lp-brand-name">MedClaim <em>Navigator AI</em></div>
                <div class="lp-brand-tag">Health Insurance Intelligence</div>
            </div>
        </div>
        <div class="lp-nav-pill">Policy &amp; Claim Assistant</div>
    </div>
    """)

    # ------------------------------------------------------------------
    # CENTERED HERO
    # ------------------------------------------------------------------
    _html(f"""
    <div class="lp-hero">
        <div class="lp-hero-emblem">
            {_logo_svg(56)}
        </div>
        <div class="lp-badge"><i></i>AI-POWERED HEALTH INSURANCE INTELLIGENCE</div>
        <h1>
            Understand Your Health Insurance.
            <span>Make Smarter Decisions.</span>
        </h1>
        <p>
            Simplify complicated insurance policies with AI.
            Understand coverage, compare benefits, identify
            exclusions, and prepare for insurance claims with confidence.
        </p>
    </div>
    """)

    # Centered CTA buttons
    _, btn_col1, btn_col2, _ = st.columns([1.2, 1, 1, 1.2])

    with btn_col1:
        if st.button(
            "Get Started →",
            type="primary",
            use_container_width=True
        ):
            st.session_state.current_page = "Signup"
            st.rerun()

    with btn_col2:
        if st.button(
            "Sign In",
            use_container_width=True
        ):
            st.session_state.current_page = "Login"
            st.rerun()

    # Key value strip under CTAs
    _html(f"""
    <div class="lp-highlights">
        <div class="lp-hl-item">{_ico(_P_CHECK, 16)} Clause-level PDF citations</div>
        <div class="lp-hl-item">{_ico(_P_CHECK, 16)} Side-by-side policy comparison</div>
        <div class="lp-hl-item">{_ico(_P_CHECK, 16)} Instant claim checklists</div>
    </div>
    """)

    # ------------------------------------------------------------------
    # FEATURES
    # ------------------------------------------------------------------
    _html("""
    <div class="lp-head">
        <div class="lp-eyebrow">FEATURES</div>
        <h2>Everything You Need to Understand Your Policy</h2>
        <p>One workspace for reading, questioning, and comparing your health insurance.</p>
    </div>
    """)

    features = [
        (_ico(_P_CHAT), "tone-blue", "AI Policy Assistant",
         "Ask questions in plain language and receive answers grounded directly in your policy documents."),
        (_ico(_P_COMPARE), "tone-teal", "Policy Comparison",
         "Compare coverage limits, waiting periods, exclusions, and sub-limits across plans."),
        (_ico(_P_SEARCH), "tone-violet", "Policy Analysis",
         "Surface hidden conditions, co-pay rules, and complicated insurance terminology."),
        (_ico(_P_CLAIM), "tone-amber", "Claim Assistance",
         "Generate tailored document checklists and verify claim eligibility requirements."),
    ]

    columns = st.columns(4)

    for column, (icon, tone, title, text) in zip(columns, features):
        with column:
            _html(f"""
            <div class="lp-card">
                <div class="lp-icon {tone}">{icon}</div>
                <h3>{title}</h3>
                <p>{text}</p>
            </div>
            """)

    # ------------------------------------------------------------------
    # HOW IT WORKS
    # ------------------------------------------------------------------
    _html("""
    <div class="lp-head">
        <div class="lp-eyebrow">HOW IT WORKS</div>
        <h2>How MedClaim Works</h2>
        <p>Three simple steps to decode your health coverage.</p>
    </div>
    """)

    step_data = [
        ("01", "Upload Your Policy",
         "Upload one or more health insurance PDF policy wordings securely."),
        ("02", "Analyse with AI",
         "Our retrieval engine indexes clauses, waiting periods, and exclusions."),
        ("03", "Make Informed Decisions",
         "Get clear answers, compare plans, and prepare accurate claims."),
    ]

    steps = st.columns(3)

    for col, (num, title, text) in zip(steps, step_data):
        with col:
            _html(f"""
            <div class="lp-card lp-step">
                <div class="lp-step-num">{num}</div>
                <h3>{title}</h3>
                <p>{text}</p>
            </div>
            """)

    # ------------------------------------------------------------------
    # CLOSING BANNER
    # ------------------------------------------------------------------
    _html(f"""
    <div class="lp-cta">
        <div class="lp-cta-logo">{_logo_svg(44)}</div>
        <h2>Ready to understand your policy?</h2>
        <p>Create an account or sign in using the buttons above to get started.</p>
    </div>
    """)

    # ------------------------------------------------------------------
    # FOOTER
    # ------------------------------------------------------------------
    _html(f"""
    <div class="lp-footer">
        <div class="lp-brand">
            {_logo_svg(34)}
            <div class="lp-brand-name">MedClaim <em>Navigator AI</em></div>
        </div>
        <p>
            AI-Powered Health Insurance Policy Interpretation,
            Comparison and Claim Assistance System.
        </p>
        <div class="lp-footer-note">
            Informational tool only. Always confirm details with your insurer.
        </div>
        <div class="lp-footer-copy">© 2026 MedClaim Navigator AI</div>
    </div>
    """)