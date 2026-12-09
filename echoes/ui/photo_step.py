"""Step 1: upload a photograph and request a question."""

import streamlit as st

from ..clients import get_deepseek_client
from ..questions import generate_memory_question


def render_photo_step() -> None:
    st.markdown("---")
    st.markdown("## 1. Choose a photograph")
    uploaded_photo = st.file_uploader("Upload an old family photo", type=["jpg", "jpeg", "png"])

    if uploaded_photo:
        photo_bytes = uploaded_photo.getvalue()
        mime_type = uploaded_photo.type or "image/jpeg"
        st.session_state.photo_bytes = photo_bytes
        st.session_state.photo_type = mime_type
        st.session_state.photo_name = uploaded_photo.name
        st.image(photo_bytes, caption="Your chosen photograph", use_container_width=True)

        if st.button("Ask me about this memory"):
            client = get_deepseek_client()
            with st.spinner("Taking a thoughtful look at your photograph..."):
                try:
                    st.session_state.question = generate_memory_question(client, photo_bytes, mime_type)
                    st.session_state.transcript = None
                    st.session_state.story = None
                    st.session_state.video_bytes = None
                    st.session_state.show_story = False
                except Exception as exc:
                    st.error(f"Could not generate a question: {exc}")