"""Step 3: review the transcript, tune the captions, prepare the story page."""

import streamlit as st

from ..captions import build_captions
from ..clients import get_deepseek_client
from ..story import polish_story


def render_transcript_step() -> None:
    if not st.session_state.transcript:
        return

    st.markdown("<div class='echoes-divider'>Step three</div>", unsafe_allow_html=True)
    st.markdown("## Your memory, written down")

    edited = st.text_area(
        "What you said",
        value=st.session_state.transcript,
        key="transcript_editor",
        height=150,
    )
    if edited.strip() and edited.strip() != st.session_state.transcript:
        if st.button("Save my edits", key="save_transcript"):
            st.session_state.transcript = edited.strip()
            # The story and the film were built from the old wording — rebuild them.
            st.session_state.story = None
            st.session_state.video_prompt = None
            st.session_state.video_bytes = None
            st.session_state.show_story = False
            st.rerun()

    st.caption(
        "Check the transcription — you can correct names and places here. "
        "Your story page will be built from this text."
    )

    _render_caption_editor()

    if st.session_state.story:
        return

    if st.button("Prepare my story page", key="prepare_story"):
        client = get_deepseek_client()
        try:
            with st.spinner("Writing your story page… this may take a moment."):
                story = polish_story(client, st.session_state.transcript)
        except Exception as exc:
            st.error(f"Could not prepare the story page: {exc}")
            return
        st.session_state.story = story
        st.session_state.show_story = True
        st.rerun()


def _render_caption_editor() -> None:
    """Let the narrator fix the caption wording before the video is made."""
    if not st.session_state.caption_text:
        return

    cue_count = st.session_state.caption_vtt.count("-->") if st.session_state.caption_vtt else 0
    with st.expander(f"Closed captions for your video ({cue_count} cues)", expanded=False):
        st.caption(
            "These lines appear on the video and can be switched on or off by the "
            "viewer. Filler words were removed; your wording is otherwise unchanged."
        )
        caption_text = st.text_area(
            "Caption text",
            value=st.session_state.caption_text,
            key="caption_editor",
            height=140,
        )
        if st.button("Rebuild captions", key="rebuild_captions"):
            captions = build_captions(
                caption_text.strip() or st.session_state.caption_text,
                st.session_state.narration_duration_ms,
            )
            st.session_state.caption_text = captions.text
            st.session_state.caption_vtt = captions.vtt
            st.session_state.caption_srt = captions.srt
            st.rerun()

        if st.session_state.caption_vtt and st.toggle("Preview caption file", key="preview_vtt"):
            st.code(st.session_state.caption_vtt, language="text")
