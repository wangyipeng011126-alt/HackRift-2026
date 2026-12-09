"""Transcribe a recording via the DeepSeek ASR API."""

from dataclasses import dataclass

import requests

from .secrets import _secret

ASR_URL = "https://api.deepseek.com/v1/tools/asr"
MAX_AUDIO_SECONDS = 120
MAX_AUDIO_BYTES = 8 * 1024 * 1024


class TranscriptionError(RuntimeError):
    """Raised when speech-to-text fails in a way the user can act on."""


@dataclass(frozen=True)
class Transcription:
    """ASR output. DeepSeek returns no word timings, only a total duration."""

    text: str
    duration_ms: int | None = None

    @property
    def duration_seconds(self) -> float | None:
        return self.duration_ms / 1000 if self.duration_ms else None


def transcribe_audio(audio_file) -> Transcription:
    api_key = _secret("DEEPSEEK_API_KEY")
    if not api_key:
        raise TranscriptionError("DeepSeek API key not found.")

    audio_bytes = audio_file.getvalue()
    if not audio_bytes:
        raise TranscriptionError("The recording is empty. Please record your memory again.")
    if len(audio_bytes) > MAX_AUDIO_BYTES:
        raise TranscriptionError(
            "That recording is larger than the 8 MB limit. Please record a shorter memory."
        )

    filename = audio_file.name or "recording.wav"
    response = requests.post(
        ASR_URL,
        headers={"Authorization": f"Bearer {api_key}"},
        files={"file": (filename, audio_bytes, audio_file.type or "audio/wav")},
        timeout=120,
    )
    if not response.ok:
        raise TranscriptionError(
            f"DeepSeek transcription failed ({response.status_code}). "
            f"Requires 16-bit PCM WAV or Ogg Opus, max {MAX_AUDIO_SECONDS}s and 8MB. "
            f"Server said: {response.text[:300]}"
        )

    payload = response.json()
    text = (payload.get("text") or "").strip()
    duration_ms = payload.get("duration_ms")

    if not text:
        raise TranscriptionError(
            "No speech was recognised in that recording. Please try again, a little "
            "closer to the microphone."
        )
    return Transcription(text=text, duration_ms=duration_ms)
