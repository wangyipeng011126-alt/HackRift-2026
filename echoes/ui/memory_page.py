"""Final memory page — shown after the story has been prepared."""

import html

import streamlit as st

from ..clients import get_deepseek_client
from ..state import reset_memory_state
from ..video import generate_video_with_ark, merge_video_with_narration
from ..video_prompt import build_video_prompt
from .styles import render_polaroid


def render_memory_page() -> None:
    if not (st.session_state.story or st.session_state.transcript):
        # Nothing to present (e.g. a stale flag after a reset) — step back politely.
        st.session_state.show_story = False
        st.rerun()

    st.markdown("<div class='echoes-divider'>A memory to keep</div>", unsafe_allow_html=True)

    if st.session_state.photo_bytes:
        render_polaroid(st.session_state.photo_bytes, st.session_state.photo_type)
    _render_story()

    if st.session_state.audio_bytes:
        st.markdown("### Hear the memory")
        st.audio(st.session_state.audio_bytes, format=st.session_state.audio_type)

    st.markdown("### A cinematic memory")
    _render_video_section()

    st.caption(
        "Made with Echoes. The original voice recording is kept alongside the written story."
    )

    if st.button("Create another memory", key="restart", on_click=reset_memory_state):
        pass
    st.stop()


def _render_story() -> None:
    story_text = st.session_state.story or st.session_state.transcript or ""
    paragraphs = [
        html.escape(block).replace("\n", "<br>")
        for block in story_text.split("\n\n")
        if block.strip()
    ]
    st.write("")
    st.markdown("### A story in their own words")
    body = "".join(f"<p>{paragraph}</p>" for paragraph in paragraphs)
    st.markdown(f"<div class='echoes-card'>{body}</div>", unsafe_allow_html=True)


@st.fragment
def _render_video_section() -> None:
    if st.session_state.video_bytes:
        _render_finished_video()
        return

    st.caption(
        "Your photograph becomes a short film, and your own voice becomes the narration. "
        "Making it usually takes a minute or two."
    )
    burn_into_download = st.checkbox(
        "Burn the captions into the downloaded file",
        value=False,
        key="burn_captions",
        help=(
            "The player always lets the viewer switch captions on or off. Burning them in "
            "is only for the downloaded MP4, which then cannot toggle them off."
        ),
    )

    if not st.button("Create my cinematic memory video", key="create_video"):
        return

    if not (st.session_state.photo_bytes and st.session_state.audio_bytes):
        st.error("A photograph and a voice recording are required to make the video.")
        return

    try:
        with st.spinner("Making your cinematic memory… this may take a couple of minutes."):
            if not st.session_state.video_prompt:
                st.session_state.video_prompt = build_video_prompt(
                    st.session_state.story or st.session_state.transcript,
                    get_deepseek_client(),
                )
            raw_video = generate_video_with_ark(
                st.session_state.photo_bytes,
                st.session_state.photo_type or "image/jpeg",
                prompt=st.session_state.video_prompt,
            )
            merged = merge_video_with_narration(
                raw_video,
                st.session_state.audio_bytes,
                st.session_state.audio_type,
                captions_vtt=st.session_state.caption_vtt if burn_into_download else None,
            )
        st.session_state.video_bytes = merged
    except Exception as exc:
        st.error(f"Could not create the video: {exc}")
        return

    st.rerun(scope="fragment")


def _render_finished_video() -> None:
    vtt = st.session_state.caption_vtt    # Captions are the first track, so the player shows them by default and the
    # viewer can switch them off from the player's caption menu.
    subtitles = {"English": vtt, "Captions off": ""} if vtt else None

    st.video(st.session_state.video_bytes, subtitles=subtitles)

    if vtt:
        st.caption(
            "Closed captions are on. Use the player's caption menu (or the CC button) "
            "to switch them off and on again."
        )

    download_col, srt_col, vtt_col = st.columns([2, 1, 1])
    with download_col:
        st.download_button(
            "Download the memory video",
            data=st.session_state.video_bytes,
            file_name="echoes_memory.mp4",
            mime="video/mp4",
            key="download_video",
        )
    if st.session_state.caption_srt:
        with srt_col:
            st.download_button(
                "Captions (.srt)",
                data=st.session_state.caption_srt,
                file_name="echoes_memory.srt",
                mime="text/plain",
                key="download_srt",
            )
    if vtt:
        with vtt_col:
            st.download_button(
                "Captions (.vtt)",
                data=vtt,
                file_name="echoes_memory.vtt",
                mime="text/vtt",
                key="download_vtt",
            )
