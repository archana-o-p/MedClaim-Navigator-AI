import html

import streamlit as st

from src.utils import (
    save_uploaded_pdf,
    get_uploaded_policies,
    delete_policy
)

from src.vector_store import build_vector_store_from_pdfs
from src.rag_engine import MedClaimRAG


# ----------------------------------------------------------------------
# ICONS (inline SVG, monochrome line icons matching AI Assistant)
# ----------------------------------------------------------------------
_SVG = (
    '<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" '
    'stroke="currentColor" stroke-width="1.75" stroke-linecap="round" '
    'stroke-linejoin="round">{p}</svg>'
)

_ICON_FOLDER = _SVG.format(
    s=20,
    p='<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7z"/>'
)
_ICON_DOC = _SVG.format(
    s=15,
    p='<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/>'
      '<path d="M14 3v5h5M9 13h6M9 17h4"/>'
)
_ICON_DOC_LG = _SVG.format(
    s=24,
    p='<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/>'
      '<path d="M14 3v5h5M9 13h6M9 17h4"/>'
)
_ICON_CHECK = _SVG.format(
    s=18,
    p='<path d="M20 6L9 17l-5-5"/>'
)
_ICON_CLOCK = _SVG.format(
    s=18,
    p='<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'
)
_ICON_WARN = _SVG.format(
    s=18,
    p='<path d="M12 9v4M12 17h.01"/>'
      '<path d="M10.3 3.9L1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/>'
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
    --gpt-danger: #ef4444;
    --gpt-danger-soft: rgba(239, 68, 68, 0.12);
    --gpt-warn: #f59e0b;
    --gpt-warn-soft: rgba(245, 158, 11, 0.12);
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

/* ---------- Top Header Bar (Clean, Dark, Single-Line Chips) ---------- */
.mc-mp-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    padding: 0.25rem 0 1.15rem 0;
    margin-bottom: 1.5rem;
    border-bottom: 1px solid var(--gpt-border);
}
.mc-mp-header-left {
    display: flex;
    align-items: center;
    gap: 12px;
    min-width: 0;
}
.mc-mp-header-icon {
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
.mc-mp-title {
    font-size: 1.15rem;
    font-weight: 600;
    color: #ffffff !important;
    letter-spacing: -0.015em;
    line-height: 1.25;
}
.mc-mp-sub {
    font-size: 0.82rem;
    color: var(--gpt-muted) !important;
    margin-top: 2px;
}
.mc-mp-chips {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-shrink: 0;
}
.mc-mp-chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 0.75rem;
    font-weight: 500;
    color: #d1d5db !important;
    background: var(--gpt-surface);
    border: 1px solid var(--gpt-border);
    padding: 5px 11px;
    border-radius: 999px;
    white-space: nowrap;
}
.mc-mp-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--gpt-accent);
    box-shadow: 0 0 8px rgba(16, 163, 127, 0.7);
}
.mc-mp-dot.wait {
    background: var(--gpt-warn);
    box-shadow: none;
}
@media (max-width: 720px) {
    .mc-mp-header {
        flex-direction: column;
        align-items: flex-start;
    }
}

/* ---------- Numbered Sections ---------- */
.mc-mp-sec {
    display: flex;
    align-items: center;
    gap: 12px;
    margin: 1.5rem 0 0.85rem 0;
}
.mc-mp-sec-num {
    width: 26px;
    height: 26px;
    border-radius: 50%;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.76rem;
    font-weight: 600;
    background: var(--gpt-surface);
    border: 1px solid var(--gpt-border-strong);
    color: #ffffff !important;
}
.mc-mp-sec-title {
    font-size: 0.96rem;
    font-weight: 600;
    color: #ffffff !important;
    line-height: 1.25;
}
.mc-mp-sec-sub {
    font-size: 0.8rem;
    color: var(--gpt-muted) !important;
    margin-top: 2px;
}

/* ---------- File Uploader (Dark Dropzone) ---------- */
[data-testid="stFileUploader"] {
    background: transparent !important;
}
[data-testid="stFileUploader"] label {
    display: none !important;
}
[data-testid="stFileUploaderDropzone"] {
    background-color: #262626 !important;
    border: 1px dashed rgba(255, 255, 255, 0.2) !important;
    border-radius: 14px !important;
    padding: 1.15rem 1.25rem !important;
    transition: background-color 0.15s ease, border-color 0.15s ease !important;
}
[data-testid="stFileUploaderDropzone"]:hover {
    background-color: var(--gpt-surface) !important;
    border-color: rgba(255, 255, 255, 0.34) !important;
}
[data-testid="stFileUploaderDropzoneInstructions"] div,
[data-testid="stFileUploaderDropzoneInstructions"] span,
[data-testid="stFileUploaderDropzoneInstructions"] small {
    color: var(--gpt-text) !important;
}
[data-testid="stFileUploaderDropzoneInstructions"] small {
    color: var(--gpt-muted) !important;
}
[data-testid="stFileUploaderDropzone"] svg {
    fill: var(--gpt-muted) !important;
    color: var(--gpt-muted) !important;
}
[data-testid="stFileUploaderDropzone"] button {
    background-color: var(--gpt-surface-2) !important;
    color: #ffffff !important;
    border: 1px solid var(--gpt-border-strong) !important;
    border-radius: 10px !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
}
[data-testid="stFileUploaderDropzone"] button:hover {
    background-color: #424242 !important;
}

[data-testid="stFileUploaderFile"] {
    background-color: var(--gpt-surface) !important;
    border: 1px solid var(--gpt-border) !important;
    border-radius: 10px !important;
    padding: 6px 12px !important;
    margin-top: 6px !important;
}
[data-testid="stFileUploaderFileName"] {
    color: #ffffff !important;
    font-size: 0.85rem !important;
}

/* ---------- Buttons ---------- */
[data-testid="stBaseButton-primary"],
.stButton > button[kind="primary"] {
    background-color: #ffffff !important;
    color: #171717 !important;
    border: none !important;
    border-radius: 12px !important;
    min-height: 42px !important;
    font-size: 0.88rem !important;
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

[data-testid="stBaseButton-secondary"],
.stButton > button[kind="secondary"] {
    background-color: var(--gpt-surface) !important;
    color: var(--gpt-text) !important;
    border: 1px solid var(--gpt-border-strong) !important;
    border-radius: 10px !important;
    min-height: 36px !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
    box-shadow: none !important;
    transition: all 0.15s ease !important;
}
[data-testid="stBaseButton-secondary"] p,
.stButton > button[kind="secondary"] p {
    color: var(--gpt-text) !important;
}
[data-testid="stBaseButton-secondary"]:hover,
.stButton > button[kind="secondary"]:hover {
    background-color: var(--gpt-danger-soft) !important;
    border-color: rgba(239, 68, 68, 0.4) !important;
    color: #fca5a5 !important;
}
[data-testid="stBaseButton-secondary"]:hover p,
.stButton > button[kind="secondary"]:hover p {
    color: #fca5a5 !important;
}

/* ---------- Policy Document Cards ---------- */
[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #262626 !important;
    border: 1px solid var(--gpt-border) !important;
    border-radius: 14px !important;
    padding: 4px 10px !important;
    margin-bottom: 8px !important;
    transition: border-color 0.15s ease, background-color 0.15s ease !important;
}
[data-testid="stVerticalBlockBorderWrapper"]:hover {
    background-color: var(--gpt-surface) !important;
    border-color: var(--gpt-border-strong) !important;
}
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stHorizontalBlock"] {
    align-items: center !important;
}

.mc-mp-doc {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 2px 0;
}
.mc-mp-doc-badge {
    width: 36px;
    height: 36px;
    border-radius: 9px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--gpt-accent-soft);
    border: 1px solid rgba(16, 163, 127, 0.3);
    color: var(--gpt-accent) !important;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.04em;
}
.mc-mp-doc-name {
    font-size: 0.9rem;
    font-weight: 500;
    color: #ffffff !important;
    word-break: break-word;
    line-height: 1.35;
}
.mc-mp-doc-sub {
    font-size: 0.76rem;
    color: var(--gpt-muted) !important;
    margin-top: 2px;
}
.mc-mp-doc-index {
    display: inline-block;
    font-size: 0.73rem;
    font-weight: 600;
    color: var(--gpt-muted) !important;
    background: #1f1f1f;
    border: 1px solid var(--gpt-border);
    padding: 3px 10px;
    border-radius: 999px;
    text-align: center;
}

/* ---------- Delete Confirmation Box ---------- */
.mc-mp-confirm {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    background: var(--gpt-danger-soft);
    border: 1px solid rgba(239, 68, 68, 0.32);
    border-radius: 12px;
    padding: 14px 16px;
    margin: 10px 0 12px 0;
    font-size: 0.85rem;
    line-height: 1.55;
    color: #fecaca !important;
}
.mc-mp-confirm-icon {
    color: var(--gpt-danger) !important;
    margin-top: 2px;
    flex-shrink: 0;
}
.mc-mp-confirm b {
    color: #ffffff !important;
    font-weight: 600;
}

/* ---------- Empty State & Status Callouts (Dark, Zero White Box) ---------- */
.mc-mp-empty {
    text-align: center;
    background: #262626;
    border: 1px dashed var(--gpt-border-strong);
    border-radius: 14px;
    padding: 34px 20px;
}
.mc-mp-empty-icon {
    width: 42px;
    height: 42px;
    border-radius: 11px;
    margin: 0 auto 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--gpt-surface);
    border: 1px solid var(--gpt-border);
    color: var(--gpt-muted) !important;
}
.mc-mp-empty-title {
    font-size: 0.96rem;
    font-weight: 600;
    color: #ffffff !important;
    margin-bottom: 4px;
}
.mc-mp-empty-text {
    font-size: 0.83rem;
    color: var(--gpt-muted) !important;
}

.mc-mp-status {
    display: flex;
    align-items: center;
    gap: 14px;
    background: #262626 !important;
    border: 1px solid var(--gpt-border) !important;
    border-radius: 14px;
    padding: 14px 16px;
    margin-bottom: 12px;
}
.mc-mp-status.ok {
    border-left: 3px solid var(--gpt-accent) !important;
}
.mc-mp-status.wait {
    border-left: 3px solid var(--gpt-warn) !important;
}
.mc-mp-status-icon {
    width: 36px;
    height: 36px;
    border-radius: 10px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
}
.mc-mp-status.ok .mc-mp-status-icon {
    background: var(--gpt-accent-soft);
    color: var(--gpt-accent) !important;
}
.mc-mp-status.wait .mc-mp-status-icon {
    background: var(--gpt-warn-soft);
    color: var(--gpt-warn) !important;
}
.mc-mp-status-title {
    font-size: 0.9rem;
    font-weight: 600;
    color: #ffffff !important;
}
.mc-mp-status-text {
    font-size: 0.82rem;
    color: var(--gpt-muted) !important;
    margin-top: 2px;
}

.mc-mp-hint {
    display: flex;
    align-items: center;
    gap: 10px;
    background: #262626;
    border: 1px solid var(--gpt-border);
    border-radius: 12px;
    padding: 12px 14px;
    font-size: 0.83rem;
    color: var(--gpt-muted) !important;
    margin-bottom: 8px;
}
.mc-mp-hint svg {
    color: var(--gpt-muted) !important;
    flex-shrink: 0;
}

/* ---------- Alerts & Captions ---------- */
[data-testid="stAlert"],
[data-testid="stAlert"] > div {
    background-color: #28292b !important;
    border: 1px solid var(--gpt-border-strong) !important;
    border-left: 3px solid var(--gpt-accent) !important;
    border-radius: 10px !important;
    color: var(--gpt-text) !important;
}
[data-testid="stAlert"] p,
[data-testid="stAlert"] span {
    color: #e5e7eb !important;
    font-size: 0.85rem !important;
}
[data-testid="stCaptionContainer"] p {
    color: var(--gpt-muted) !important;
    font-size: 0.78rem !important;
    margin-top: 10px !important;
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


def _section(number: str, title: str, subtitle: str):
    _html(f"""
    <div class="mc-mp-sec">
        <div class="mc-mp-sec-num">{number}</div>
        <div>
            <div class="mc-mp-sec-title">{title}</div>
            <div class="mc-mp-sec-sub">{subtitle}</div>
        </div>
    </div>
    """)


def clear_old_results():
    """Clear old AI results after the knowledge base changes."""

    st.session_state.chat_history = []
    st.session_state.analysis_result = None
    st.session_state.analysis_category = None

    st.session_state.pop("comparison_result", None)
    st.session_state.pop("claim_result", None)


def rebuild_knowledge_base(policies):
    """Rebuild FAISS using the currently available policy PDFs."""

    vector_store, chunks = build_vector_store_from_pdfs(policies)

    st.session_state.vector_store = vector_store
    st.session_state.rag_engine = MedClaimRAG(vector_store)
    st.session_state.indexed_chunk_count = len(chunks)

    clear_old_results()

    return len(chunks)


def render_my_policies():

    # ==================================================
    # THEME
    # ==================================================
    _html(_CSS)

    # ==================================================
    # HEADER
    # ==================================================

    try:
        header_policies = get_uploaded_policies()
    except Exception:
        header_policies = []

    header_count = len(header_policies)
    header_ready = st.session_state.get("vector_store") is not None

    status_chip = (
        '<span class="mc-mp-chip"><span class="mc-mp-dot"></span>Ready for questions</span>'
        if header_ready
        else '<span class="mc-mp-chip"><span class="mc-mp-dot wait"></span>Not prepared yet</span>'
    )

    _html(f"""
    <div class="mc-mp-header">
        <div class="mc-mp-header-left">
            <div class="mc-mp-header-icon">{_ICON_FOLDER}</div>
            <div>
                <div class="mc-mp-title">My Policies</div>
                <div class="mc-mp-sub">Upload and manage your health insurance documents in one place.</div>
            </div>
        </div>
        <div class="mc-mp-chips">
            <span class="mc-mp-chip">{_ICON_DOC} {header_count} {'policy' if header_count == 1 else 'policies'}</span>
            {status_chip}
        </div>
    </div>
    """)

    # ==================================================
    # 1. UPLOAD POLICIES
    # ==================================================

    _section("1", "Upload your policies", "Add your health insurance documents in PDF format.")

    uploaded_files = st.file_uploader(
        "Select insurance PDF documents",
        type=["pdf"],
        accept_multiple_files=True,
        key="policy_upload"
    )

    if uploaded_files:

        if st.button(
            "Save Uploaded Policies",
            use_container_width=True,
            type="primary"
        ):

            saved_count = 0

            try:

                with st.spinner("Saving policy documents..."):

                    for uploaded_file in uploaded_files:

                        save_uploaded_pdf(uploaded_file)
                        saved_count += 1

                st.success(
                    f"{saved_count} policy document(s) saved successfully."
                )

                st.rerun()

            except Exception as error:

                st.error(f"Upload failed: {error}")

    # ==================================================
    # 2. DISPLAY AND DELETE POLICIES
    # ==================================================

    _section("2", "Your uploaded policies", "Review the documents you have added.")

    try:

        policies = get_uploaded_policies()

        st.session_state.uploaded_policies = policies

    except Exception as error:

        st.error(f"Could not retrieve policies: {error}")
        policies = []

    if policies:

        for index, policy in enumerate(policies, start=1):

            filename = policy.name

            with st.container(border=True):

                col1, col2, col3 = st.columns([5.2, 0.9, 1.3])

                with col1:

                    _html(f"""
                    <div class="mc-mp-doc">
                        <div class="mc-mp-doc-badge">PDF</div>
                        <div>
                            <div class="mc-mp-doc-name">{html.escape(str(filename))}</div>
                            <div class="mc-mp-doc-sub">Health insurance policy document</div>
                        </div>
                    </div>
                    """)

                with col2:

                    _html(f'<div class="mc-mp-doc-index">#{index:02d}</div>')

                with col3:

                    if st.button(
                        "Delete",
                        key=f"delete_policy_{filename}",
                        use_container_width=True
                    ):

                        st.session_state.confirm_delete = filename
                        st.rerun()

        # ----------------------------------------------
        # DELETE CONFIRMATION
        # ----------------------------------------------

        confirm_filename = st.session_state.get("confirm_delete")

        if confirm_filename:

            _html(f"""
            <div class="mc-mp-confirm">
                <div class="mc-mp-confirm-icon">{_ICON_WARN}</div>
                <div>
                    <b>Delete this policy?</b><br>
                    Are you sure you want to delete
                    <b>{html.escape(str(confirm_filename))}</b>?
                    It will also be removed from your assistant once your
                    policies are updated.
                </div>
            </div>
            """)

            confirm_col1, confirm_col2 = st.columns(2)

            with confirm_col1:

                if st.button(
                    "Yes, Delete Policy",
                    key="confirm_policy_delete",
                    type="primary",
                    use_container_width=True
                ):

                    try:

                        with st.spinner(
                            "Deleting policy and updating your assistant..."
                        ):

                            deleted = delete_policy(confirm_filename)

                            if not deleted:

                                st.error("Policy file was not found.")

                            else:

                                remaining_policies = get_uploaded_policies()

                                st.session_state.uploaded_policies = (
                                    remaining_policies
                                )

                                # Rebuild using only remaining PDFs.
                                if remaining_policies:

                                    try:

                                        chunk_count = rebuild_knowledge_base(
                                            remaining_policies
                                        )

                                        st.success(
                                            "Policy deleted successfully. "
                                            "Your assistant has been updated."
                                        )

                                    except Exception as rebuild_error:

                                        # Do not continue using the old
                                        # in-memory knowledge base.
                                        st.session_state.vector_store = None
                                        st.session_state.rag_engine = None
                                        st.session_state.indexed_chunk_count = 0

                                        clear_old_results()

                                        st.error(
                                            "The policy was deleted, but your "
                                            "assistant could not be updated. "
                                            f"Error: {rebuild_error}"
                                        )

                                else:

                                    # No PDFs remain.
                                    st.session_state.vector_store = None
                                    st.session_state.rag_engine = None
                                    st.session_state.indexed_chunk_count = 0

                                    clear_old_results()

                                    st.success(
                                        "Policy deleted successfully. "
                                        "No policy documents remain."
                                    )

                                st.session_state.pop(
                                    "confirm_delete", None
                                )

                                st.rerun()

                    except Exception as error:

                        st.error(
                            f"Unable to delete policy: {error}"
                        )

            with confirm_col2:

                if st.button(
                    "Cancel",
                    key="cancel_policy_delete",
                    use_container_width=True
                ):

                    st.session_state.pop("confirm_delete", None)
                    st.rerun()

    else:

        _html(f"""
        <div class="mc-mp-empty">
            <div class="mc-mp-empty-icon">{_ICON_DOC_LG}</div>
            <div class="mc-mp-empty-title">No policies uploaded yet</div>
            <div class="mc-mp-empty-text">
                Upload a PDF above to get started.
            </div>
        </div>
        """)

        st.session_state.uploaded_policies = []

    # ==================================================
    # 3. PREPARE POLICIES FOR QUESTIONS
    # ==================================================

    _section(
        "3", "Prepare for questions",
        "Get your policies ready so the assistant can answer questions."
    )

    vector_store = st.session_state.get("vector_store")

    if vector_store:

        _html(f"""
        <div class="mc-mp-status ok">
            <div class="mc-mp-status-icon">{_ICON_CHECK}</div>
            <div>
                <div class="mc-mp-status-title">Your policies are ready</div>
                <div class="mp-status-text">
                    Ask questions anytime in the AI Assistant.
                </div>
            </div>
        </div>
        """)

    else:

        _html(f"""
        <div class="mc-mp-status wait">
            <div class="mc-mp-status-icon">{_ICON_CLOCK}</div>
            <div>
                <div class="mc-mp-status-title">Not prepared yet</div>
                <div class="mc-mp-status-text">
                    Prepare your policies so the assistant can answer
                    your questions.
                </div>
            </div>
        </div>
        """)

    # ==================================================
    # 4. BUILD / REBUILD KNOWLEDGE BASE
    # ==================================================

    if policies:

        if st.button(
            "Prepare / Update My Policies",
            use_container_width=True,
            type="primary"
        ):

            try:

                with st.spinner(
                    "Reading your policies and getting them ready..."
                ):

                    chunk_count = rebuild_knowledge_base(policies)

                st.success(
                    "Your policies are ready! You can now ask questions "
                    "in the AI Assistant."
                )

                st.rerun()

            except Exception as error:

                st.error(
                    f"We couldn't prepare your policies: {error}"
                )

    else:

        _html(f"""
        <div class="mc-mp-hint">
            {_ICON_INFO}
            <span>Upload at least one PDF before preparing your policies.</span>
        </div>
        """)

    st.caption(
        "Tip: upload the complete policy document, including the terms and "
        "schedule, for the most accurate answers."
    )