"""Step 2: show the question, record, transcribe, build captions."""

import inspect
from types import SimpleNamespace

import streamlit as st

from ..captions import build_captions, clean_transcript
from ..clients import get_deepseek_client
from ..media import audio_extension, media_duration_seconds
from ..state import reset_captions
from ..transcription import transcribe_audio

# 16 kHz mono keeps a full 120 s recording comfortably under the 8 MB ASR limit.
_AUDIO_INPUT_KWARGS = (
    {"sample_rate": 16000}
    if "sample_rate" in inspect.signature(st.audio_input).parameters
    else {}
)


def render_question_step() -> None:
    if not st.session_state.question:
        return

    st.markdown("<div class='echoes-divider'>Step two</div>", unsafe_allow_html=True)
    st.markdown("## Let's talk about it")
    st.markdown(f"<div class='echoes-question'>{st.session_state.question}</div>", unsafe_allow_html=True)
    st.markdown(
        "<p class='small-note'>There is no right or wrong answer. Share whatever you "
        "remember, even if it is just a little.</p>",
        unsafe_allow_html=True,
    )

    recording = st.audio_input(
        "Tap the microphone to record your story",
        key="voice_recording",
        **_AUDIO_INPUT_KWARGS,
    )
    if recording:
        audio_bytes = recording.getvalue()
        if audio_bytes != st.session_state.audio_bytes:
            st.session_state.audio_bytes = audio_bytes
            st.session_state.audio_type = recording.type or "audio/wav"
            reset_captions()

    # Everything below is drawn from session state, so the player and the
    # transcribe button stay in step with what the rest of the flow holds.
    if not st.session_state.audio_bytes:
        return

    st.audio(st.session_state.audio_bytes, format=st.session_state.audio_type)

    if st.session_state.transcript:
        return

    if not st.button("Transcribe my recording", key="transcribe"):
        return

    try:
        with st.spinner("Listening to your recording… this may take a moment."):
            result = transcribe_audio(
                SimpleNamespace(
                    getvalue=lambda: st.session_state.audio_bytes,
                    name="recording" + "." + audio_extension(st.session_state.audio_type),
                    type=st.session_state.audio_type,
                )
            )
            client = get_deepseek_client()
            cleaned = clean_transcript(client, result.text)

            duration_ms = result.duration_ms
            probed = media_duration_seconds(
                st.session_state.audio_bytes,
                audio_extension(st.session_state.audio_type),
            )
            if probed:
                duration_ms = int(round(probed * 1000))

            captions = build_captions(cleaned, duration_ms)
    except Exception as exc:
        st.error(str(exc))
        return

    st.session_state.transcript = result.text
    st.session_state.narration_duration_ms = duration_ms
    st.session_state.caption_text = captions.text
    st.session_state.caption_vtt = captions.vtt
    st.session_state.caption_srt = captions.srt
    # The editors seed themselves from the text above, so their widget keys are
    # left alone here (setting them would override the widget's own value).
    st.rerun()
