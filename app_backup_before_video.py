import base64
import os

import requests
import streamlit as st
from openai import OpenAI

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

def get_client():
    """Create an OpenAI-compatible client pointed at DeepSeek."""
    api_key = None
    try:
        api_key = st.secrets.get("DEEPSEEK_API_KEY")
    except Exception:
        pass
    api_key = api_key or os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        st.error("DeepSeek API key not found. Add DEEPSEEK_API_KEY to your environment or Streamlit secrets.")
        st.info("See the README for setup instructions. Do not paste your API key into this chat or commit it to Git.")
        st.stop()
    return OpenAI(api_key=api_key, base_url="https://api.deepseek.com")

def image_to_data_url(image_bytes: bytes, mime_type: str) -> str:
    encoded = base64.b64encode(image_bytes).decode("utf-8")
    return f"data:{mime_type};base64,{encoded}"

def generate_memory_question(client, image_bytes: bytes, mime_type: str) -> str:
    data_url = image_to_data_url(image_bytes, mime_type)
    response = client.chat.completions.create(
        model="deepseek-flash",
        temperature=0.7,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a warm, patient and curious grandchild helping an older adult "
                    "share a memory. Look carefully at the photograph, but do not assume you "
                    "know the people, place, date, relationships, or events shown. Ask exactly "
                    "ONE open-ended, specific, gentle question that could spark a happy or "
                    "meaningful memory. Keep it under 2 sentences. Do not say 'In this photo'. "
                    "Do not pressure the person to remember; it is okay if they do not remember."
                ),
            },
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "Please suggest one thoughtful question about this photograph."},
                    {"type": "image_url", "image_url": {"url": data_url, "detail": "high"}},
                ],
            },
        ],
    )
    return response.choices[0].message.content.strip()

def transcribe_audio(audio_file) -> str:
    """Send a WAV or Ogg Opus recording to DeepSeek's speech-to-text API."""
    api_key = None
    try:
        api_key = st.secrets.get("DEEPSEEK_API_KEY")
    except Exception:
        pass
    api_key = api_key or os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise RuntimeError("DeepSeek API key not found. Please check your setup.")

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
            "DeepSeek ASR requires a 16-bit PCM WAV or Ogg Opus file, up to 120 seconds and 8 MB."
        )
    return response.json()["text"].strip()

def polish_story(client, transcript: str) -> str:
    response = client.chat.completions.create(
        model="deepseek-flash",
        temperature=0.3,
        messages=[
            {
                "role": "system",
                "content": (
                    "Turn the transcript into a short, warm first-person memory for a family "
                    "album. Preserve the speaker's meaning, details, uncertainty and voice. "
                    "Do not invent names, dates, places, relationships, events or emotions. "
                    "If the transcript is already clear, make only light edits. Return only "
                    "the story, in 1-3 short paragraphs."
                ),
            },
            {"role": "user", "content": transcript},
        ],
    )
    return response.choices[0].message.content.strip()

# ---------- Session state ----------
for key, default in {
    "photo_bytes": None,
    "photo_type": None,
    "photo_name": None,
    "question": None,
    "audio_bytes": None,
    "audio_type": None,
    "transcript": None,
    "story": None,
    "show_story": False,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ---------- Header ----------
st.markdown("<div style='text-align:center; padding: 1.2rem 0 .5rem'>", unsafe_allow_html=True)
st.markdown("# Echoes")
st.markdown("### Every photo holds a story. Every voice deserves to be remembered.")
st.markdown("<p class='small-note'>A gentle AI companion for preserving family memories.</p></div>", unsafe_allow_html=True)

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
    st.caption("Made with Echoes. The original voice recording is kept alongside the written story.")
    if st.button("Create another memory"):
        for key in ["photo_bytes", "photo_type", "photo_name", "question", "audio_bytes",
                    "audio_type", "transcript", "story", "show_story"]:
            st.session_state[key] = False if key == "show_story" else None
        st.rerun()
    st.stop()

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
        client = get_client()
        with st.spinner("Taking a thoughtful look at your photograph..."):
            try:
                st.session_state.question = generate_memory_question(client, photo_bytes, mime_type)
                st.session_state.transcript = None
                st.session_state.story = None
                st.session_state.show_story = False
            except Exception as exc:
                st.error(f"Could not generate a question: {exc}")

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
            client = get_client()
            with st.spinner("Listening to your memory..."):
                try:
                    st.session_state.transcript = transcribe_audio(recording)
                    st.session_state.story = None
                except Exception as exc:
                    st.error(f"Could not transcribe the recording: {exc}")

if st.session_state.transcript:
    st.markdown("## 3. Your memory, written down")
    st.write(st.session_state.transcript)
    st.caption("Please check the transcription. You can keep the original wording or create a lightly edited story page.")
    if st.button("Prepare my story page"):
        client = get_client()
        with st.spinner("Preparing your memory page..."):
            try:
                st.session_state.story = polish_story(client, st.session_state.transcript)
                st.session_state.show_story = True
                st.rerun()
            except Exception as exc:
                st.error(f"Could not prepare the story page: {exc}")

st.markdown("---")
st.caption("Echoes is a prototype. Ask permission before recording anyone, and avoid uploading sensitive photographs or personal information without consent.")
