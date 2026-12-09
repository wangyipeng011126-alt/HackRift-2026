"""Transcribe a recording via the DeepSeek ASR API."""

import requests

from .secrets import _secret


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