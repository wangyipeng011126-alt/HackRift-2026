"""Session state defaults and reset."""

import streamlit as st

_DEFAULTS = {
    "photo_bytes": None, "photo_type": None, "photo_name": None,
    "question": None, "audio_bytes": None, "audio_type": None,
    "transcript": None, "narration_duration_ms": None,
    "caption_text": None, "caption_vtt": None, "caption_srt": None,
    "story": None, "video_prompt": None, "video_bytes": None,
    "show_story": False,
}

_CAPTION_KEYS = ("transcript", "narration_duration_ms", "caption_text",
                 "caption_vtt", "caption_srt")

# Widgets that hold user input. Their values live in session state only while the
# widget exists, so they must be dropped (not set to None) to really clear them —
# otherwise a "new" memory still shows the previous photograph or recording.
_WIDGET_KEYS = ("photo_upload", "voice_recording", "transcript_editor", "caption_editor")


def init_session_state() -> None:
    for key, default in _DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = default


def _clear_widgets(*keys: str) -> None:
    """Forget widget values so the controls render empty again.

    Only safe from a button callback (Streamlit lets callbacks touch widgets
    before the script re-runs, but not after they have been drawn).
    """
    for key in keys:
        st.session_state.pop(key, None)


def reset_captions() -> None:
    """Clear everything derived from a recording (called when re-recording)."""
    for key in _CAPTION_KEYS:
        st.session_state[key] = None
    _clear_widgets("transcript_editor", "caption_editor")
    st.session_state.story = None
    st.session_state.video_prompt = None
    st.session_state.video_bytes = None


def reset_memory_state() -> None:
    """Start over: drop the memory and every widget that still displays it."""
    for key in ["photo_bytes", "photo_type", "photo_name", "question",
                "audio_bytes", "audio_type", *_CAPTION_KEYS, "story",
                "video_prompt", "video_bytes"]:
        st.session_state[key] = None
    st.session_state.show_story = False
    _clear_widgets(*_WIDGET_KEYS)
