import base64
import os
import subprocess
import tempfile
import time
from pathlib import Path

import imageio_ffmpeg
import requests
import streamlit as st
from openai import OpenAI
from arkruntime import Ark  # New SDK import

st.set_page_config(
    page_title="Echoes: Your AI Memory Companion",
    page_icon="📷",
    layout="centered",
)

# ---------- Styling ----------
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

# ---------- Config ----------
SEEDANCE_PROMPT = (
    "A gentle, cinematic slow-motion shot of this family photograph. "
    "Warm nostalgic lighting, soft film grain, subtle parallax and depth. "
    "Preserve the original appearance, faces and scene of the people in the photo. "
    "Do not add new people, change identities, or alter the setting."
)

# ---------- Clients & Helpers ----------
def _secret(name: str):
    val = None
    try:
        val = st.secrets.get(name)
    except Exception:
        pass
    return val or os.getenv(name)

def get_deepseek_client():
    api_key = _secret("DEEPSEEK_API_KEY")
    if not api_key:
        st.error("DeepSeek API key not found. Add DEEPSEEK_API_KEY to your secrets.")
        st.stop()
    return OpenAI(api_key=api_key, base_url="https://api.deepseek.com")

def get_ark_client():
    """Initialize and return the BytePlus Ark client."""
    api_key = _secret("ARK_API_KEY")
    if not api_key:
        st.error("BytePlus ARK_API_KEY not found. Add ARK_API_KEY to your secrets.")
        st.stop()
    # Initialize with the international BytePlus endpoint
    return Ark(
        api_key=api_key,
        base_url="https://ark.ap-southeast.bytepluses.com/api/v3"[reference:2]
    )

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

# ---------- DeepSeek Functions (Unchanged) ----------
def generate_memory_question(client, image_bytes: bytes, mime_type: str) -> str:
    data_url = image_to_data_url(image_bytes, mime_type)
    response = client.chat.completions.create(
        model="deepseek-flash",
        temperature=0.7,
        messages=[
            {"role": "system", "content": (
                "You are a warm, patient and curious grandchild helping an older adult "
                "share a memory. Look carefully at the photograph, but do not assume you "
                "know the people, place, date, relationships, or events shown. Ask exactly "
                "ONE open-ended, specific, gentle question that could spark a happy or "
                "meaningful memory. Keep it under 2 sentences. Do not say 'In this photo'. "
                "Do not pressure the person to remember; it is okay if they do not remember."
            )},
            {"role": "user", "content": [
                {"type": "text", "text": "Please suggest one thoughtful question about this photograph."},
                {"type": "image_url", "image_url": {"url": data_url, "detail": "high"}},
            ]},
        ],
    )
    return response.choices[0].message.content.strip()

def transcribe_audio(audio_file) -> str:
    api_key = _secret("DEEPSEEK_API_KEY")
    if not api_key:
        raise RuntimeError("DeepSeek API key not found.")
    
    audio_bytes = audio_file.getvalue()
    filename = audio_file.name or "recording.wav"
    
    response = requests.post(
        "https://api.deepseek.com/v1/tools/asr",
        headers={"Authorization": f"Bearer {api_key}"},
        files={"file": (filename, audio_bytes, audio_file.type or "audio/wav")},
        timeout=120,
    )
    if not response.ok:
        raise RuntimeError(
            f"DeepSeek transcription failed ({response.status_code}): {response.text}. "
            "Requires 16-bit PCM WAV or Ogg Opus, max 120s and 8MB."
        )
    return response.json()["text"].strip()

def polish_story(client, transcript: str) -> str:
    response = client.chat.completions.create(
        model="deepseek-flash",
        temperature=0.3,
        messages=[
            {"role": "system", "content": (
                "Turn the transcript into a short, warm first-person memory for a family "
                "album. Preserve the speaker's meaning, details, uncertainty and voice. "
                "Do not invent names, dates, places, relationships, events or emotions. "
                "If the transcript is already clear, make only light edits. Return only "
                "the story, in 1-3 short paragraphs."
            )},
            {"role": "user", "content": transcript},
        ],
    )
    return response.choices[0].message.content.strip()

# ---------- BytePlus Ark Video Generation (New) ----------
def generate_video_with_ark(image_bytes: bytes, mime_type: str) -> bytes:
    """
    Generate a video using ByteDance-Seedance-1.0-pro via BytePlus ModelArk.
    This is an asynchronous process: create task -> poll -> download.
    """
    client = get_ark_client()
    data_url = image_to_data_url(image_bytes, mime_type)

    # The model ID for Seedance 1.0 Pro
    model_id = "seedance-1-0-pro-250528"[reference:3]

    # 1. Create the video generation task
    create_result = client.content_generation.tasks.create(
        model=model_id,
        content=[
            {"type": "text", "text": SEEDANCE_PROMPT},
            {
                "type": "image_url",
                "image_url": {"url": data_url},
            },
        ],
    )
    task_id = create_result.id

    # 2. Poll the task status until it succeeds or fails
    while True:
        get_result = client.content_generation.tasks.get(task_id=task_id)
        status = get_result.status

        if status == "succeeded":
            video_url = get_result.content.video_url
            break
        elif status == "failed":
            error_msg = getattr(get_result, 'error', 'Unknown error')
            raise RuntimeError(f"Ark video generation failed: {error_msg}")
        else:
            time.sleep(5)  # Wait 5 seconds before checking again[reference:4]

    # 3. Download the generated video
    video_resp = requests.get(video_url, timeout=180)
    video_resp.raise_for_status()
    return video_resp.content

# ---------- FFmpeg Narration Merge (Unchanged) ----------
def merge_video_with_narration(video_bytes: bytes, audio_bytes: bytes, audio_type: str | None) -> bytes:
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    ext = audio_extension(audio_type)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        video_path  = tmp / "ark_video.mp4"
        audio_path  = tmp / f"narration.{ext}"
        output_path = tmp / "echoes_memory.mp4"
        
        video_path.write_bytes(video_bytes)
        audio_path.write_bytes(audio_bytes)

        cmd = [
            ffmpeg_exe, "-y",
            "-stream_loop", "-1",
            "-i", str(video_path),
            "-i", str(audio_path),
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-c:v", "libx264",
            "-preset", "medium",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
            "-movflags", "+faststart",
            str(output_path),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"FFmpeg merge failed: {proc.stderr[-600:]}")
        return output_path.read_bytes()

# ---------- Session State ----------
for key, default in {
    "photo_bytes": None, "photo_type": None, "photo_name": None,
    "question": None, "audio_bytes": None, "audio_type": None,
    "transcript": None, "story": None, "video_bytes": None,
    "show_story": False,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ---------- Header ----------
st.markdown("<div style='text-align:center; padding: 1.2rem 0 .5rem'>", unsafe_allow_html=True)
st.markdown("# Echoes")
st.markdown("### Every photo holds a story. Every voice deserves to be remembered.")
st.markdown("<p class='small-note'>A gentle AI companion for preserving family memories.</p></div>", unsafe_allow_html=True)

# ---------- Final Memory Page ----------
if st.session_state.show_story:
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
        st.caption("BytePlus ModelArk will turn the photograph into a short cinematic clip, using the original voice recording as narration.")
        if st.button("Create my cinematic memory video"):
            if not (st.session_state.photo_bytes and st.session_state.audio_bytes):
                st.error("A photograph and a voice recording are required to make the video.")
            else:
                with st.spinner("Creating a cinematic memory with ByteDance-Seedance-1.0-pro... this can take a minute."):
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
    
    if st.button("Create another memory"):
        for key in ["photo_bytes", "photo_type", "photo_name", "question",
                    "audio_bytes", "audio_type", "transcript", "story",
                    "video_bytes"]:
            st.session_state[key] = None
        st.session_state.show_story = False
        st.rerun()
    st.stop()

# ---------- Step 1: Photograph ----------
st.markdown("---")
st.markdown("## 1. Choose a photograph")
uploaded_photo = st.file_uploader("Upload an old family photo", type=["jpg", "jpeg", "png"])

if uploaded_photo:
    photo_bytes = uploaded_photo.getvalue()
    mime_type = uploaded_photo.type or "image/jpeg"
    st.session_state.photo_bytes = photo_bytes
    st.session_state.photo_type = mime_type
    st.session_state.photo_name = uploaded_photo.name
    st.image(photo_bytes, caption="Your chosen photograph", use_container_width=True)

    if st.button("Ask me about this memory"):
        client = get_deepseek_client()
        with st.spinner("Taking a thoughtful look at your photograph..."):
            try:
                st.session_state.question = generate_memory_question(client, photo_bytes, mime_type)
                st.session_state.transcript = None
                st.session_state.story = None
                st.session_state.video_bytes = None
                st.session_state.show_story = False
            except Exception as exc:
                st.error(f"Could not generate a question: {exc}")

# ---------- Step 2/3: Question + Recording ----------
if st.session_state.question:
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

# ---------- Step 4: Transcript + Story ----------
if st.session_state.transcript:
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

st.markdown("---")
st.caption("Echoes is a prototype. Ask permission before recording anyone, and avoid uploading sensitive photographs or personal information without consent.")