"""
Chat rendering components.
- render_message: renders a single stored message (user or assistant) from history
- render_sources: collapsible "Sources (n)" panel under an assistant message
"""

import streamlit as st
from ui.components import render_source_chips


def render_message(msg: dict, idx: int) -> None:
    """Render a stored message (from session_state.messages) with full formatting."""
    role = msg["role"]
    avatar = ":material/person:" if role == "user" else ":material/school:"

    with st.chat_message(role, avatar=avatar):
        st.markdown(msg["content"])

        if role == "assistant":
            meta = msg.get("meta") or {}
            if meta.get("truncated"):
                st.warning(
                    "This response was truncated — increase **Max Response Tokens** in the sidebar "
                    "or ask a more focused question.",
                    icon=":material/content_cut:",
                )

            sources = msg.get("sources")
            if sources:
                render_sources(sources, meta)

            _render_action_bar(msg, idx)


def render_sources(sources: list, meta: dict) -> None:
    """Render a collapsible Sources (n) panel with file and page chips."""
    total_time = meta.get("total_time", 0)
    time_str = f" · {total_time:.1f}s" if total_time else ""
    label = f"Sources ({len(sources)}){time_str}"

    with st.expander(label, icon=":material/menu_book:", expanded=False):
        for i, s in enumerate(sources, 1):
            render_source_chips(s, i)

        if meta.get("retrieval_time"):
            st.caption(
                f"Retrieval: {meta['retrieval_time']:.2f}s · "
                f"Generation: {meta.get('gen_time', 0):.2f}s"
            )


def _render_action_bar(msg: dict, idx: int) -> None:
    """Render Regenerate / Copy / feedback buttons under an assistant message."""
    feedback = st.session_state.get("feedback", {})
    current_feedback = feedback.get(idx)

    with st.container(key=f"action-bar-{idx}"):
        col_regen, col_copy, col_spacer, col_up, col_down = st.columns([2.2, 1.5, 3.5, 0.8, 0.8])

        with col_regen:
            if st.button(
                "Regenerate",
                icon=":material/refresh:",
                key=f"regen_{idx}",
                help="Regenerate this answer",
            ):
                st.session_state.pending_query = st.session_state.get("last_query")
                # Remove all messages from this assistant reply onwards
                st.session_state.messages = st.session_state.messages[:idx - 1]
                st.rerun()

        with col_copy:
            copy_key = f"show_copy_{idx}"
            if st.button(
                "Copy",
                icon=":material/content_copy:",
                key=f"copy_{idx}",
                help="Show text for copying",
            ):
                st.session_state[copy_key] = not st.session_state.get(copy_key, False)

        with col_up:
            up_style = "primary" if current_feedback == 1 else "secondary"
            if st.button(
                "",
                icon=":material/thumb_up:",
                key=f"up_{idx}",
                type=up_style,
                help="Good answer",
            ):
                st.session_state.feedback[idx] = 1 if current_feedback != 1 else None

        with col_down:
            dn_style = "primary" if current_feedback == -1 else "secondary"
            if st.button(
                "",
                icon=":material/thumb_down:",
                key=f"dn_{idx}",
                type=dn_style,
                help="Poor answer",
            ):
                st.session_state.feedback[idx] = -1 if current_feedback != -1 else None

        if st.session_state.get(f"show_copy_{idx}"):
            st.code(msg["content"], language=None)
