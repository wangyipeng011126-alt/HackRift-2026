"""BytePlus Ark video generation and ffmpeg narration merge."""

import subprocess
import tempfile
import time
from pathlib import Path
from typing import Callable

import imageio_ffmpeg
import requests

from .clients import get_ark_client
from .config import SEEDANCE_PROMPT, VIDEO_MODEL_ID, VIDEO_MODEL_PARAMS
from .media import audio_extension, image_to_data_url, media_duration_seconds

POLL_SECONDS = 5
DEFAULT_TIMEOUT_SECONDS = 900

# ASS style applied when captions are burned into the downloaded video.
BURNED_CAPTION_STYLE = (
    "FontName=DejaVu Sans,FontSize=20,PrimaryColour=&H00FFFFFF,"
    "OutlineColour=&H8C000000,BorderStyle=1,Outline=2,Shadow=0,"
    "Alignment=2,MarginV=32"
)

ProgressCallback = Callable[[float, str], None]
UsageCallback = Callable[[dict], None]


def generate_video_with_ark(
    image_bytes: bytes,
    mime_type: str,
    *,
    prompt: str | None = None,
    on_progress: ProgressCallback | None = None,
    on_usage: UsageCallback | None = None,
    timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS,
    **model_params,
) -> bytes:
    """Generate a video using ByteDance-Seedance-1.0-pro via BytePlus ModelArk.

    ``prompt`` overrides the default cinematic prompt (see
    :func:`echoes.video_prompt.build_video_prompt`). ``model_params`` is forwarded
    to the Ark task request, so knobs such as ``duration``, ``resolution`` or
    ``draft`` can be set without editing this function.
    """
    client = get_ark_client()
    data_url = image_to_data_url(image_bytes, mime_type)

    def report(fraction: float, message: str) -> None:
        if on_progress:
            on_progress(fraction, message)

    params = {**VIDEO_MODEL_PARAMS, **model_params}
    content = [
        {"type": "text", "text": prompt or SEEDANCE_PROMPT},
        {
            "type": "image_url",
            "image_url": {"url": data_url},
        },
    ]

    report(0.04, "Sending your photograph to BytePlus ModelArk…")
    create_result = _create_task(client, content, params, report)
    task_id = create_result.id

    deadline = time.monotonic() + timeout_seconds
    started = time.monotonic()
    while True:
        get_result = client.content_generation.tasks.get(task_id=task_id)
        status = get_result.status

        if status == "succeeded":
            video_url = get_result.content.video_url
            if on_usage:
                usage = getattr(get_result, "usage", None)
                on_usage({
                    "model": getattr(get_result, "model", VIDEO_MODEL_ID),
                    "duration": getattr(get_result, "duration", None),
                    "resolution": getattr(get_result, "resolution", None),
                    "completion_tokens": getattr(usage, "completion_tokens", None) if usage else None,
                    "total_tokens": getattr(usage, "total_tokens", None) if usage else None,
                })
            break
        if status == "failed":
            error = getattr(get_result, "error", None) or "Unknown error"
            raise RuntimeError(f"Ark video generation failed: {error}")
        if status in ("cancelled", "expired"):
            raise RuntimeError(f"Ark video generation was {status}.")

        elapsed = time.monotonic() - started
        if time.monotonic() >= deadline:
            raise RuntimeError(
                f"Ark video generation timed out after {timeout_seconds}s "
                f"(task {task_id} is still {status}). The task may still finish "
                "in the BytePlus console."
            )

        report(
            min(0.08 + 0.8 * elapsed / timeout_seconds, 0.88),
            f"Seedance is painting your memory… ({elapsed:.0f}s, {status})",
        )
        time.sleep(POLL_SECONDS)

    report(0.9, "Downloading the cinematic clip…")
    video_resp = requests.get(video_url, timeout=180)
    video_resp.raise_for_status()
    report(0.95, "Laying your own voice over the picture…")
    return video_resp.content


def _create_task(client, content, params: dict, report: ProgressCallback):
    """Create the generation task, tolerating accounts that reject ``watermark``.

    Only retried when the request itself was rejected, so a task is never
    submitted twice (and credits are never spent twice).
    """
    try:
        return client.content_generation.tasks.create(
            model=VIDEO_MODEL_ID, content=content, **params
        )
    except Exception as exc:
        if "watermark" not in params or not _is_request_rejection(exc):
            raise
        report(0.05, "This plan does not allow watermark control — retrying…")
        retry_params = {k: v for k, v in params.items() if k != "watermark"}
        return client.content_generation.tasks.create(
            model=VIDEO_MODEL_ID, content=content, **retry_params
        )


def _is_request_rejection(exc: Exception) -> bool:
    """True when the API refused the parameters (not a network/quota failure)."""
    status = getattr(exc, "status_code", None)
    if status is None:
        status = getattr(getattr(exc, "response", None), "status_code", None)
    if status == 400:
        return True
    message = str(exc).lower()
    return any(token in message for token in ("invalid_parameter", "invalid parameter",
                                              "unsupported parameter", "400"))


def _ffmpeg_exe() -> str:
    return imageio_ffmpeg.get_ffmpeg_exe()


def _escape_filter_path(path: str) -> str:
    out = str(path)
    for char in ("\\", ":", "'", ",", "[", "]"):
        out = out.replace(char, "\\" + char)
    return out


def merge_video_with_narration(
    video_bytes: bytes,
    audio_bytes: bytes,
    audio_type: str | None,
    captions_vtt: str | None = None,
) -> bytes:
    """Loop the generated clip under the voice recording, optionally burning captions."""
    ext = audio_extension(audio_type)
    narration_seconds = media_duration_seconds(audio_bytes, ext)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        video_path = tmp / "ark_video.mp4"
        audio_path = tmp / f"narration.{ext}"
        output_path = tmp / "echoes_memory.mp4"

        video_path.write_bytes(video_bytes)
        audio_path.write_bytes(audio_bytes)

        cmd = [
            _ffmpeg_exe(), "-y",
            "-stream_loop", "-1",
            "-i", str(video_path),
            "-i", str(audio_path),
            "-map", "0:v:0",
            "-map", "1:a:0",
        ]

        if captions_vtt:
            vtt_path = tmp / "captions.vtt"
            vtt_path.write_text(captions_vtt, encoding="utf-8")
            style = _escape_filter_path(f"filename='{vtt_path}'")
            cmd += ["-vf", f"subtitles={style}:force_style='{BURNED_CAPTION_STYLE}'"]

        cmd += [
            "-c:v", "libx264",
            "-preset", "medium",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
            "-movflags", "+faststart",
        ]
        # ``-stream_loop -1`` and ``-shortest`` alone leave a silent tail: the
        # looped video keeps encoding past the end of the narration. Cap the
        # output explicitly so the clip ends exactly when the voice does.
        if narration_seconds:
            cmd += ["-t", f"{narration_seconds:.3f}"]
        cmd.append(str(output_path))
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"FFmpeg merge failed: {proc.stderr[-600:]}")
        return output_path.read_bytes()
