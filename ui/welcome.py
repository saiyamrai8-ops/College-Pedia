"""
Welcome screen — shown when no messages exist yet.
Renders the hero, a light 3-step stepper, and 4 clickable example prompt cards.
Sets st.session_state.pending_query when a card is clicked.
"""

import streamlit as st
from ui.components import render_hero, render_stepper

EXAMPLE_QUESTIONS = [
    "Summarize the key topics and their weightage from my syllabus",
    "Build me a 7-day exam preparation plan with 4 hours/day",
    "Explain the most important algorithm in my notes with examples",
    "Generate 5 university-style exam questions for Unit 1",
]

EXAMPLE_ICONS = [
    ":material/analytics:",
    ":material/calendar_month:",
    ":material/lightbulb:",
    ":material/edit_note:",
]


def render_welcome(is_indexed: bool = False) -> None:
    """Render the welcome screen. Sets st.session_state.pending_query on card click."""
    render_hero()
    render_stepper(has_uploads=is_indexed, is_indexed=is_indexed)

    st.markdown(
        '<div class="sr-prompts-heading">Try an example prompt</div>',
        unsafe_allow_html=True,
    )

    with st.container(key="example-grid"):
        row1_cols = st.columns(2)
        row2_cols = st.columns(2)
        all_cols = row1_cols + row2_cols

        for col, question, icon in zip(all_cols, EXAMPLE_QUESTIONS, EXAMPLE_ICONS):
            with col:
                if st.button(
                    question,
                    icon=icon,
                    use_container_width=True,
                    key=f"example_{hash(question)}",
                ):
                    st.session_state.pending_query = question
