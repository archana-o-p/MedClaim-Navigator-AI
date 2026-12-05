# views/common.py

import streamlit as st


def render_ai_result(result):
    """Display an AI response, sources, and retrieval relevance."""

    if not isinstance(result, dict):
        st.error("The AI engine returned an unexpected response.")
        return

    answer = result.get("answer", "No answer was generated.")
    sources = result.get("sources", [])
    confidence = result.get("confidence", {})

    st.markdown("### AI Response")
    st.markdown(answer)

    st.divider()

    # Retrieval relevance indicator
    st.markdown("### Retrieval Relevance")

    level = confidence.get("level", "Unknown")
    score = confidence.get("score", 0)
    description = confidence.get("description", "")

    if level == "High":
        st.success(f"{level} relevance — {score}/100")
    elif level == "Moderate":
        st.warning(f"{level} relevance — {score}/100")
    elif level == "Low":
        st.error(f"{level} relevance — {score}/100")
    else:
        st.info("Relevance information is unavailable.")

    if description:
        st.caption(description)

    st.caption(
        "This is a retrieval relevance heuristic. It is not a measure "
        "of factual accuracy, policy coverage, or claim approval probability."
    )

    # Source references
    st.markdown("### Sources")

    if sources:
        for source in sources:
            document = source.get("document", "Unknown document")
            page = source.get("page", "Unknown")
            distance = source.get("distance")

            with st.container(border=True):
                st.markdown(f"**{document}**")
                st.caption(f"Page: {page}")

                if distance is not None:
                    st.caption(f"Retrieval distance: {distance}")
    else:
        st.info("No source passages were returned for this response.")