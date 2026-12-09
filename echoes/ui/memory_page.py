"""Final memory page — shown after the story has been prepared."""

import base64
import streamlit as st

from ..state import reset_memory_state
from ..video import generate_video_with_ark, merge_video_with_narration


def render_memory_page() -> None:
    st.markdown("---")
    st.markdown("## A memory to keep")

    # 1. 渲染相框 (使用 Base64 确保 CSS 完美生效)
    if st.session_state.photo_bytes:
        b64_img = base64.b64encode(st.session_state.photo_bytes).decode("utf-8")
        mime_type = st.session_state.photo_type or "image/jpeg"
        
        st.markdown(f"""
            <div class='polaroid'>
                <img src="data:{mime_type};base64,{b64_img}" />
            </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.markdown("### A story in their own words")
    
    # 2. 渲染故事卡片
    story_text = st.session_state.story or st.session_state.transcript
    st.markdown(f"<div class='echoes-card'>{story_text}</div>", unsafe_allow_html=True)

    # 3. 播放原声
    if st.session_state.audio_bytes:
        st.markdown("### Hear the memory")
        st.audio(st.session_state.audio_bytes, format=st.session_state.audio_type)

    # 4. 视频生成与展示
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
        st.caption("BytePlus ModelArk will turn the photograph into a short cinematic clip, using the original voice recording as narration.")
        if st.button("Create my cinematic memory video"):
            if not (st.session_state.photo_bytes and st.session_state.audio_bytes):
                st.error("A photograph and a voice recording are required to make the video.")
            else:
                with st.spinner("Creating a cinematic memory with ByteDance-Seedance-1.0-pro… this can take a minute."):
                    try:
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

    # 5. 重置按钮
    if st.button("Create another memory"):
        reset_memory_state()
        st.rerun()
    st.stop()