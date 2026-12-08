import base64
import os
import subprocess
import tempfile
import time
from pathlib import Path

import imageio_ffmpeg
import requests
import streamlit as st
from arkruntime import Ark
from openai import OpenAI

st.set_page_config(
    page_title="Echoes: Your AI Memory Companion",
    page_icon="📷",
    layout="centered",
)

# ---------- Styling（保持不变）----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600&family=Playfair+Display:wght@500;600;700&display=swap');
.stApp { background: #f5f0e6; color: #302a24; }
h1, h2, h3 { font-family: 'Playfair Display', Georgia, serif !important; color: #49392d; }
p, label, div { font-family: 'DM Sans', sans-serif; }
.echoes-card {
    background: #fffdf8; border: 1px solid #e8ddcc; border-radius: 18px;
    padding: 1.25rem; box-shadow: 0 8px 24px rgba(70, 52, 34, .07);
}
.echoes-question {
    background: #eee5d6; border-left: 4px solid #a77b50;
    padding: 1rem 1.1rem; border-radius: 8px; font-size: 1.12rem;
}
.polaroid {
    background: #fff; padding: 14px 14px 42px; max-width: 560px;
    margin: 0 auto; box-shadow: 0 8px 24px rgba(0,0,0,.15);
    transform: rotate(-1deg);
}
.small-note { color: #76695c; font-size: .9rem; }
.stButton > button {
    background: #75563d; color: white; border: 0; border-radius: 999px;
    padding: .65rem 1.25rem; font-weight: 600;
}
.stButton > button:hover { background: #5c422f; color: white; }
</style>
""", unsafe_allow_html=True)

# ---------- 配置 ----------
SEEDANCE_MODEL_ID = "dreamina-seedance-2-5-260628"  # 官方模型 ID，见 BytePlus 文档
SEEDANCE_PROMPT = (
    "A gentle, cinematic slow-motion shot of this family photograph. "
    "Warm nostalgic lighting, soft film grain, subtle parallax and depth. "
    "Preserve the original appearance, faces and scene of the people in the photo. "
    "Do not add new people, change identities, or alter the setting."
)

# ---------- 客户端 ----------
def _secret(name: str):
    val = None
    try:
        val = st.secrets.get(name)
    except Exception:
        pass
    return val or os.getenv(name)

def get_client():
    api_key = _secret("DEEPSEEK_API_KEY")
    if not api_key:
        st.error("DeepSeek API key not found.")
        st.stop()
    return OpenAI(api_key=api_key, base_url="https://api.deepseek.com")

def get_ark_client():
    api_key = _secret("ARK_API_KEY")
    if not api_key:
        st.error("ARK_API_KEY not found. Add it to .streamlit/secrets.toml or your environment.")
        st.stop()
    return Ark(
        base_url="https://ark.ap-southeast.bytepluses.com/api/v3",
        api_key=api_key,
    )

# ---------- 辅助函数（image_to_data_url / audio_extension 保持不变）----------
def image_to_data_url(image_bytes: bytes, mime_type: str) -> str:
    encoded = base64.b64encode(image_bytes).decode("utf-8")
    return f"data:{mime_type};base64,{encoded}"

def audio_extension(audio_type: str | None) -> str:
    t = (audio_type or "").lower()
    if "wav" in t:   return "wav"
    if "ogg" in t or "opus" in t: return "ogg"
    if "mp3" in t or "mpeg" in t: return "mp3"
    if "mp4" in t or "m4a" in t:  return "m4a"
    return "wav"

# ---------- DeepSeek 部分（generate_memory_question / transcribe_audio / polish_story 完全保持不变）----------
# ... 保持你原有代码不动 ...

# ---------- Seedance 2.5：图生视频 ----------
def generate_seedance_video(image_bytes: bytes, mime_type: str) -> bytes:
    client = get_ark_client()
    data_url = image_to_data_url(image_bytes, mime_type)

    # 1) 创建视频生成任务
    create_result = client.content_generation.tasks.create(
        model=SEEDANCE_MODEL_ID,
        content=[
            {"type": "text", "text": SEEDANCE_PROMPT},
            {
                "type": "image_url",
                "image_url": {"url": data_url},
                "role": "first_frame",   # 明确指定这张图作为首帧
            },
        ],
        # 可根据需要显式指定：duration=5, ratio="16:9"
    )
    task_id = create_result.id

    # 2) 轮询任务状态，最长等待 15 分钟
    deadline = time.time() + 900
    while time.time() < deadline:
        task = client.content_generation.tasks.get(task_id=task_id)
        status = str(task.status).lower()

        if status in ("succeeded", "success"):
            video_url = task.content.video_url
            resp = requests.get(video_url, timeout=180)
            resp.raise_for_status()
            return resp.content

        if status in ("failed", "cancelled"):
            # task.error 里通常会有具体原因（额度不足、内容审核等）
            raise RuntimeError(f"Seedance task {status}: {getattr(task, 'error', 'no detail')}")

        time.sleep(5)

    raise RuntimeError("Seedance video generation timed out after 15 minutes.")

# ---------- FFmpeg 旁白合并（merge_video_with_narration 完全保持不变）----------
# ... 保持你原有代码不动 ...

# ---------- Session state ----------
for key, default in {
    "photo_bytes": None, "photo_type": None, "photo_name": None,
    "question": None, "audio_bytes": None, "audio_type": None,
    "transcript": None, "story": None, "video_bytes": None,
    "show_story": False,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ---------- Header（保持不变）----------
st.markdown("<div style='text-align:center; padding: 1.2rem 0 .5rem'>", unsafe_allow_html=True)
st.markdown("# Echoes")
st.markdown("### Every photo holds a story. Every voice deserves to be remembered.")
st.markdown("<p class='small-note'>A gentle AI companion for preserving family memories.</p></div>", unsafe_allow_html=True)

# ---------- 最终记忆页 ----------
if st.session_state.show_story:
    # ... 照片、故事、音频部分保持不变 ...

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
        st.caption("Seedance 2.5 will turn the photograph into a short cinematic clip, "
                   "using the original voice recording as narration.")
        if st.button("Create my cinematic memory video"):
            if not (st.session_state.photo_bytes and st.session_state.audio_bytes):
                st.error("A photograph and a voice recording are required.")
            else:
                with st.spinner("Creating a cinematic memory with Seedance 2.5…"):
                    try:
                        raw_video = generate_seedance_video(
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

    # ... 重置按钮保持不变 ...
    st.stop()

# ---------- 后续步骤（照片上传 → 提问 → 录音 → 转写 → 故事页）保持不变 ----------
# ...