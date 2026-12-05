import streamlit as st

from auth.authentication import signup, login


def _logo_svg(size: int = 44) -> str:
    """Custom MedClaim Navigator AI emblem matching the landing and login pages."""
    return (
        f'<svg viewBox="0 0 40 40" width="{size}" height="{size}" fill="none" '
        f'xmlns="http://www.w3.org/2000/svg">'
        f'<defs>'
        f'<linearGradient id="mcGradSignup" x1="4" y1="4" x2="36" y2="36" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0%" stop-color="#6a9fff"/>'
        f'<stop offset="100%" stop-color="#3b76f6"/>'
        f'</linearGradient>'
        f'<linearGradient id="mcGlowSignup" x1="0" y1="0" x2="40" y2="40" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0%" stop-color="#4f8cff" stop-opacity="0.28"/>'
        f'<stop offset="100%" stop-color="#2dd4bf" stop-opacity="0.08"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<rect x="2" y="2" width="36" height="36" rx="10" fill="url(#mcGlowSignup)" stroke="rgba(106,159,255,0.45)" stroke-width="1.3"/>'
        f'<path d="M20 7.5L30.5 11.8V19.6C30.5 26.2 26 31.4 20 33.5C14 31.4 9.5 26.2 9.5 19.6V11.8L20 7.5Z" '
        f'fill="rgba(79,140,255,0.14)" stroke="url(#mcGradSignup)" stroke-width="1.8" stroke-linejoin="round"/>'
        f'<path d="M20 14.5V24.5M15 19.5H25" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round"/>'
        f'<circle cx="27.5" cy="12.5" r="2.2" fill="#2dd4bf"/>'
        f'</svg>'
    )


_SIGNUP_CSS = """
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
}

/* ---------- ChatGPT-style Dark Canvas ---------- */
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
section.main {
    background:
        radial-gradient(ellipse 75% 45% at 50% -10%, rgba(79, 140, 255, 0.11), transparent 65%),
        var(--mc-bg) !important;
}
[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stAppDeployButton"], .stDeployButton,
[data-testid="stMainMenu"], #MainMenu, footer { display: none !important; }
[data-testid="stSidebar"] {
    background: var(--mc-sidebar) !important;
    border-right: 1px solid var(--mc-border) !important;
}
[data-testid="stMainBlockContainer"], .block-container {
    max-width: 1080px !important;
    padding-top: 2.2rem !important;
    padding-bottom: 3rem !important;
}

/* ---------- Sidebar Brand Color Consistency ---------- */
[data-testid="stSidebar"] .lp-brand-name,
[data-testid="stSidebar"] .lp-brand-name span,
[data-testid="stSidebar"] .lp-brand-name div {
    color: #ffffff !important;
}
[data-testid="stSidebar"] .lp-brand-name em {
    font-style: normal !important;
    color: #4f8cff !important;
}

/* ---------- Auth Header ---------- */
.auth-brand-wrap {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    margin-bottom: 16px;
}
.auth-brand-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-size: 0.78rem;
    font-weight: 650;
    color: #ffffff !important;
    background: var(--mc-surface);
    border: 1px solid var(--mc-border-strong);
    border-radius: 999px;
    padding: 5px 13px;
    margin-top: 12px;
}
.auth-brand-pill em {
    font-style: normal;
    color: var(--mc-accent) !important;
}
.auth-heading {
    font-size: 1.75rem;
    font-weight: 700;
    letter-spacing: -0.025em;
    color: #ffffff !important;
    text-align: center;
    margin: 6px 0 6px;
    line-height: 1.2;
}
.auth-subheading {
    font-size: 0.92rem;
    color: var(--mc-muted) !important;
    text-align: center;
    margin-bottom: 22px;
    line-height: 1.5;
}

/* ---------- Form Card Container ---------- */
[data-testid="stForm"] {
    background: var(--mc-surface) !important;
    border: 1px solid var(--mc-border-strong) !important;
    border-radius: 16px !important;
    padding: 26px 24px 24px !important;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.35) !important;
}

/* ---------- Labels & Inputs ---------- */
[data-testid="stForm"] label,
[data-testid="stForm"] label p {
    color: var(--mc-text) !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
}
[data-testid="stTextInput"] input {
    background: var(--mc-bg) !important;
    color: #ffffff !important;
    border: 1px solid var(--mc-border-strong) !important;
    border-radius: 10px !important;
    padding: 0.65rem 0.85rem !important;
    font-size: 0.92rem !important;
    transition: border-color 0.15s, box-shadow 0.15s;
}
[data-testid="stTextInput"] input::placeholder {
    color: #6c6e76 !important;
}
[data-testid="stTextInput"] input:focus {
    border-color: var(--mc-accent) !important;
    box-shadow: 0 0 0 2px rgba(79, 140, 255, 0.22) !important;
}
/* Password reveal eye button inside input */
[data-testid="stTextInput"] button {
    color: var(--mc-muted) !important;
    background: transparent !important;
    border: none !important;
}
[data-testid="stTextInput"] button:hover {
    color: #ffffff !important;
}

/* ---------- Checkbox Styling ---------- */
[data-testid="stCheckbox"] {
    margin-top: 4px !important;
    margin-bottom: 4px !important;
}
[data-testid="stCheckbox"] label p {
    color: var(--mc-text-2) !important;
    font-size: 0.83rem !important;
    line-height: 1.45 !important;
}

/* ---------- Primary Submit Button ---------- */
[data-testid="stFormSubmitButton"] > button {
    background: var(--mc-accent) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    min-height: 46px !important;
    font-size: 0.94rem !important;
    font-weight: 600 !important;
    margin-top: 8px !important;
    box-shadow: 0 6px 18px rgba(79, 140, 255, 0.25) !important;
    transition: background 0.15s !important;
}
[data-testid="stFormSubmitButton"] > button p {
    color: #ffffff !important;
}
[data-testid="stFormSubmitButton"] > button:hover {
    background: var(--mc-accent-hover) !important;
}

/* ---------- Secondary Navigation Buttons ---------- */
.stButton > button {
    background: var(--mc-surface) !important;
    color: var(--mc-text) !important;
    border: 1px solid var(--mc-border-strong) !important;
    border-radius: 10px !important;
    min-height: 44px !important;
    font-size: 0.9rem !important;
    font-weight: 550 !important;
    box-shadow: none !important;
    transition: background 0.15s, border-color 0.15s !important;
}
.stButton > button p {
    color: var(--mc-text) !important;
}
.stButton > button:hover {
    background: var(--mc-surface-2) !important;
    border-color: #4b4d55 !important;
}

/* ---------- Divider & Helper Text ---------- */
hr {
    border-color: var(--mc-border) !important;
    margin: 1.5rem 0 1.1rem !important;
}
.auth-prompt-text {
    text-align: center;
    font-size: 0.85rem;
    color: var(--mc-muted) !important;
    margin-bottom: 10px;
}

/* ---------- Alerts ---------- */
[data-testid="stAlert"] {
    border-radius: 10px !important;
    font-size: 0.86rem !important;
}
</style>
"""


def _html(markup: str):
    cleaned = " ".join(line.strip() for line in markup.splitlines())
    st.markdown(cleaned, unsafe_allow_html=True)


def render_signup():
    _html(_SIGNUP_CSS)

    # Standard centered auth column layout matching render_login
    _, center_col, _ = st.columns([1, 1.35, 1])

    with center_col:
        _html(f"""
        <div class="auth-brand-wrap">
            {_logo_svg(46)}
            <div class="auth-brand-pill">MedClaim <em>Navigator AI</em></div>
        </div>
        <div class="auth-heading">Create Your Account</div>
        <div class="auth-subheading">
            Start understanding your health insurance better.
        </div>
        """)

        with st.form("signup_form"):

            full_name = st.text_input(
                "Full Name",
                placeholder="Enter your full name"
            )

            email = st.text_input(
                "Email Address",
                placeholder="you@example.com"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Minimum 8 characters"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
                placeholder="Re-enter your password"
            )

            agree = st.checkbox(
                "I agree to the application's Terms and Privacy Policy."
            )

            submitted = st.form_submit_button(
                "Create Account →",
                use_container_width=True
            )

            if submitted:

                if not all([
                    full_name.strip(),
                    email.strip(),
                    password,
                    confirm_password
                ]):
                    st.error("Please complete all fields.")

                elif password != confirm_password:
                    st.error("Passwords do not match.")

                elif not agree:
                    st.error("Please accept the terms to continue.")

                else:

                    success, message = signup(
                        full_name,
                        email,
                        password
                    )

                    if success:
                        login(email, password)
                        st.success(message)
                        st.session_state.current_page = "Home"
                        st.rerun()

                    else:
                        st.error(message)

        st.divider()

        _html('<div class="auth-prompt-text">Already have an account?</div>')

        if st.button("Sign In", use_container_width=True):
            st.session_state.current_page = "Login"
            st.rerun()

        if st.button("← Back to website", use_container_width=True):
            st.session_state.current_page = "Landing"
            st.rerun()