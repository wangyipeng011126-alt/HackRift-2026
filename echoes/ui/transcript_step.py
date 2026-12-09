"""Step 4: show the transcript and prepare the story page."""

import streamlit as st

from ..clients import get_deepseek_client
from ..story import polish_story


def render_transcript_step() -> None:
    if not st.session_state.transcript:
        return

    st.markdown("## 3. Your memory, written down")
    st.write(st.session_state.transcript)
    st.caption("Please check the transcription. You can keep the original wording or create a lightly edited story page.")

    if st.button("Prepare my story page"):
        client = get_deepseek_client()
        with st.spinner("Preparing your memory page..."):
            try:
                st.session_state.story = polish_story(client, st.session_state.transcript)
                st.session_state.show_story = True
                st.rerun()
            except Exception as exc:
                st.error(f"Could not prepare the story page: {exc}")