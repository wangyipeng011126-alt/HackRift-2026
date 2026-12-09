"""Image and audio helpers."""

import base64
import re
import subprocess
import tempfile
from pathlib import Path

_DURATION_RE = re.compile(r"time=(\d+):(\d\d):(\d\d(?:\.\d+)?)")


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


def media_duration_seconds(data: bytes, suffix: str) -> float | None:
    """Return the exact duration of an audio (or video) blob, or None.

    The bundled ``imageio-ffmpeg`` ships no ``ffprobe``, so decode to null and
    read the final ``time=`` stamp off ffmpeg's progress output instead.
    """
    if not data:
        return None

    import imageio_ffmpeg  # imported lazily: only the video step needs ffmpeg

    suffix = suffix if suffix.startswith(".") else f".{suffix}"
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / f"probe{suffix}"
            path.write_bytes(data)
            proc = subprocess.run(
                [imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-i", str(path),
                 "-vn", "-f", "null", "-"],
                capture_output=True, text=True, timeout=120,
            )
        matches = _DURATION_RE.findall(proc.stderr or "")
        if not matches:
            return None
        hours, minutes, seconds = matches[-1]
        return int(hours) * 3600 + int(minutes) * 60 + float(seconds)
    except Exception:
        return None
