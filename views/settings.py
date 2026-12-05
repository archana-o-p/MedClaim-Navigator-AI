# views/settings.py

import streamlit as st


def _html(markup: str):
    """Render HTML without Streamlit turning indented lines into code blocks."""
    cleaned = " ".join(line.strip() for line in markup.splitlines())
    st.markdown(cleaned, unsafe_allow_html=True)


def _card_head(icon: str, tone: str, title: str, subtitle: str):
    _html(f"""
    <div class="sx-card-head">
        <div class="sx-card-icon {tone}">{icon}</div>
        <div>
            <div class="sx-card-title">{title}</div>
            <div class="sx-card-sub">{subtitle}</div>
        </div>
    </div>
    """)


def render_settings():

    # ------------------------------------------------------------------
    # HEADER
    # ------------------------------------------------------------------
    _html("""
    <div class="sx-hero">
        <div class="sx-eyebrow">SETTINGS</div>
        <h1>Settings &amp; preferences</h1>
        <p>Review how MedClaim Navigator AI works and how your information is handled.</p>
    </div>
    """)

    # ------------------------------------------------------------------
    # APPLICATION PREFERENCES
    # ------------------------------------------------------------------
    _html('<div class="sx-section-title">Application preferences</div>')

    with st.container(border=True):

        _card_head(
            "🎛️", "tone-blue",
            "Answer display",
            "Choose what you see alongside AI answers"
        )

        st.checkbox(
            "Show source references with AI answers",
            value=True,
            disabled=True
        )

        st.checkbox(
            "Show retrieval relevance information",
            value=True,
            disabled=True
        )

        _html("""
        <div class="sx-lock">🔒 These preferences are currently fixed and
        can't be changed yet.</div>
        """)

    # ------------------------------------------------------------------
    # PRIVACY AND DATA
    # ------------------------------------------------------------------
    _html('<div class="sx-section-title">Privacy and data</div>')

    _html("""
    <div class="sx-tiles">
        <div class="sx-tile">
            <div class="sx-tile-icon tone-teal">📄</div>
            <div>
                <div class="sx-tile-title">Policy documents</div>
                <div class="sx-tile-text">
                    Policy PDFs are currently stored in the application's
                    local policy directory.
                </div>
            </div>
        </div>
        <div class="sx-tile">
            <div class="sx-tile-icon tone-violet">🧠</div>
            <div>
                <div class="sx-tile-title">Knowledge base</div>
                <div class="sx-tile-text">
                    The FAISS knowledge base is also stored locally.
                </div>
            </div>
        </div>
    </div>
    """)

    _html("""
    <div class="sx-notice">
        <span>⚠️</span>
        <div>
            <b>Current project limitation</b><br>
            Policy files and the vector index are not yet isolated by user
            account. Do not deploy this version with multiple real users or
            confidential policy documents until user-level storage and access
            controls are implemented.
        </div>
    </div>
    """)

    # ------------------------------------------------------------------
    # ABOUT
    # ------------------------------------------------------------------
    _html('<div class="sx-section-title">About MedClaim Navigator AI</div>')

    _html("""
    <div class="sx-about">
        <div class="sx-about-logo">🛡️</div>
        <div class="sx-about-body">
            <div class="sx-about-name">MedClaim Navigator AI</div>
            <div class="sx-about-text">
                MedClaim Navigator AI helps users understand health insurance
                policy documents through document retrieval and AI-generated
                explanations.
            </div>
        </div>
        <div class="sx-version">Version 1.0 · Development build</div>
    </div>
    """)