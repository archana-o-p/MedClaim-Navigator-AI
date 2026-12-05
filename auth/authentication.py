
import streamlit as st

from auth.database import (
    initialize_database,
    register_user,
    authenticate_user
)


def initialize_auth():
    initialize_database()

    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    if "user" not in st.session_state:
        st.session_state.user = None


def signup(full_name, email, password):
    return register_user(full_name, email, password)


def login(email, password):
    user = authenticate_user(email, password)

    if user:
        st.session_state.authenticated = True
        st.session_state.user = user

        return True

    return False


def logout():
    st.session_state.authenticated = False
    st.session_state.user = None

    st.session_state.current_page = "Landing"

    # Clear application-specific session data.
    for key in [
        "vector_store",
        "rag_engine",
        "chat_history",
        "analysis_result",
        "analysis_category"
    ]:
        st.session_state.pop(key, None)


def is_authenticated():
    return (
        st.session_state.get("authenticated", False)
        and st.session_state.get("user") is not None
    )
