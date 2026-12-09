"""Step 1: upload a photograph and request a question."""

import streamlit as st

from ..clients import get_deepseek_client
from ..questions import generate_memory_question
from ..state import reset_captions
from .styles import render_polaroid


def render_photo_step() -> None:
    answered = bool(st.session_state.question)

    if answered:
        _render_finished_step()
        return

    st.markdown("<div class='echoes-divider'>Step one</div>", unsafe_allow_html=True)
    st.markdown("## Choose a photograph")
    st.markdown(
        "<p class='small-note'>An old family photo works best — the kind you have "
        "always meant to ask about.</p>",
        unsafe_allow_html=True,
    )

    _render_uploader()

    # Draw from session state, not from the uploader: what the page shows must be
    # what the rest of the flow actually has, or a cleared uploader leaves a
    # photograph on screen that no later step can use.
    if not st.session_state.photo_bytes:
        return

    render_polaroid(st.session_state.photo_bytes, _mime())

    if st.button("Ask me about this memory", key="ask_question"):
        _ask_question()


def _render_finished_step() -> None:
    """A photograph that already has its question: keep it small and out of the way."""
    st.markdown("<div class='echoes-divider'>Step one · photograph</div>", unsafe_allow_html=True)
    left, right = st.columns([1, 2], vertical_alignment="center")
    with left:
        if st.session_state.photo_bytes:
            render_polaroid(st.session_state.photo_bytes, _mime(), compact=True)
    with right:
        _render_uploader()
        st.caption("Choose a different photograph to start the memory again.")


def _render_uploader() -> None:
    uploaded_photo = st.file_uploader(
        "Upload an old family photo",
        type=["jpg", "jpeg", "png"],
        label_visibility="collapsed",
        key="photo_upload",
    )
    if not uploaded_photo:
        return

    photo_bytes = uploaded_photo.getvalue()
    if photo_bytes != st.session_state.photo_bytes:
        st.session_state.photo_bytes = photo_bytes
        st.session_state.photo_type = uploaded_photo.type or "image/jpeg"
        st.session_state.photo_name = uploaded_photo.name
        st.session_state.question = None
        reset_captions()


def _mime() -> str:
    return st.session_state.photo_type or "image/jpeg"


def _ask_question() -> None:
    client = get_deepseek_client()
    try:
        with st.spinner("Looking closely at your photograph… this may take a moment."):
            question = generate_memory_question(client, st.session_state.photo_bytes, _mime())
    except Exception as exc:
        st.error(f"Could not generate a question: {exc}")
        return
    st.session_state.question = question
    st.rerun()
