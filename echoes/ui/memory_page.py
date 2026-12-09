"""Final memory page — shown after the story has been prepared."""

import streamlit as st

from ..state import reset_memory_state
# 1. 更新导入的函数名
from ..video import generate_video_with_ark, merge_video_with_narration


def render_memory_page() -> None:
    st.markdown("---")
    st.markdown("## A memory to keep")

    if st.session_state.photo_bytes:
        st.markdown("<div class='polaroid'>", unsafe_allow_html=True)
        st.image(st.session_state.photo_bytes, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.write("")
    st.markdown("### A story in their own words")
    st.markdown("<div class='echoes-card'>", unsafe_allow_html=True)
    st.write(st.session_state.story or st.session_state.transcript)
    st.markdown("</div>", unsafe_allow_html=True)

    if st.session_state.audio_bytes:
        st.markdown("### Hear the memory")
        st.audio(st.session_state.audio_bytes, format=st.session_state.audio_type)

    st.markdown("### A cinematic memory")
    if st.session_state.video_bytes:
        st.video(st.session_state.video_bytes)
        st.download_button(
            "Download the memory video",
            data=st.session_state.video_bytes,
            file_name="echoes_memory.mp4",
            mime="video/mp4",
        )
    else:
        # 2. 更新文字提示，去掉 fal.ai 的字眼
        st.caption("BytePlus ModelArk will turn the photograph into a short cinematic clip, using the original voice recording as narration.")
        if st.button("Create my cinematic memory video"):
            if not (st.session_state.photo_bytes and st.session_state.audio_bytes):
                st.error("A photograph and a voice recording are required to make the video.")
            else:
                # 3. 更新 spinner 文字
                with st.spinner("Creating a cinematic memory with ByteDance-Seedance-1.0-pro… this can take a minute."):
                    try:
                        # 4. 调用更新后的 Ark 函数
                        raw_video = generate_video_with_ark(
                            st.session_state.photo_bytes,
                            st.session_state.photo_type or "image/jpeg",
                        )
                        merged = merge_video_with_narration(
                            raw_video,
                            st.session_state.audio_bytes,
                            st.session_state.audio_type,
                        )
                        st.session_state.video_bytes = merged
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Could not create the video: {exc}")

    st.caption("Made with Echoes. The original voice recording is kept alongside the written story.")

    if st.button("Create another memory"):
        reset_memory_state()
        st.rerun()
    st.stop()