"""Image and audio helpers."""

import base64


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