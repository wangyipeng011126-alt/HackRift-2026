"""Step 2/3: show the question, record, transcribe."""

import streamlit as st

from ..clients import get_deepseek_client
from ..transcription import transcribe_audio


def render_question_step() -> None:
    if not st.session_state.question:
        return

    st.markdown("## 2. Let's talk about it")
    st.markdown(f"<div class='echoes-question'>{st.session_state.question}</div>", unsafe_allow_html=True)
    st.markdown("There is no right or wrong answer. Share whatever you remember, even if it is just a little.")

    st.markdown("### Record your memory")
    recording = st.audio_input("Tap the microphone to record your story")
    if recording:
        st.session_state.audio_bytes = recording.getvalue()
        st.session_state.audio_type = recording.type or "audio/wav"
        st.audio(st.session_state.audio_bytes, format=st.session_state.audio_type)

        if st.button("Transcribe my recording"):
            client = get_deepseek_client()
            with st.spinner("Listening to your memory..."):
                try:
                    st.session_state.transcript = transcribe_audio(recording)
                    st.session_state.story = None
                    st.session_state.video_bytes = None
                except Exception as exc:
                    st.error(f"Could not transcribe the recording: {exc}")