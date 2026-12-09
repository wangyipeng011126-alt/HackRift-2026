"""Session state defaults and reset."""

import streamlit as st


_DEFAULTS = {
    "photo_bytes": None, "photo_type": None, "photo_name": None,
    "question": None, "audio_bytes": None, "audio_type": None,
    "transcript": None, "story": None, "video_bytes": None,
    "show_story": False,
}


def init_session_state() -> None:
    for key, default in _DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = default


def reset_memory_state() -> None:
    for key in ["photo_bytes", "photo_type", "photo_name", "question",
                "audio_bytes", "audio_type", "transcript", "story",
                "video_bytes"]:
        st.session_state[key] = None
    st.session_state.show_story = False