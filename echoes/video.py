"""fal.ai video generation and ffmpeg narration merge."""

import subprocess
import tempfile
from pathlib import Path

import fal_client
import imageio_ffmpeg
import requests

from .clients import get_fal_key
from .config import SEEDANCE_PROMPT
from .media import audio_extension, image_to_data_url


def generate_video_with_fal(image_bytes: bytes, mime_type: str) -> bytes:
    get_fal_key()  # Ensures FAL_KEY is in os.environ
    data_url = image_to_data_url(image_bytes, mime_type)

    # Using the Seedance 2.5 Image-to-Video endpoint on fal.ai
    result = fal_client.subscribe(
        "bytedance/seedance-2.5/image-to-video",
        arguments={
            "image_url": data_url,
            "prompt": SEEDANCE_PROMPT,
            "duration": 5,
            "resolution": "720p",
        },
        with_logs=True,  # Prints progress to the terminal
    )

    video_url = result["video"]["url"]
    video_resp = requests.get(video_url, timeout=180)
    video_resp.raise_for_status()
    return video_resp.content


def merge_video_with_narration(video_bytes: bytes, audio_bytes: bytes, audio_type: str | None) -> bytes:
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    ext = audio_extension(audio_type)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        video_path  = tmp / "fal_video.mp4"
        audio_path  = tmp / f"narration.{ext}"
        output_path = tmp / "echoes_memory.mp4"
        
        video_path.write_bytes(video_bytes)
        audio_path.write_bytes(audio_bytes)

        cmd = [
            ffmpeg_exe, "-y",
            "-stream_loop", "-1",       # Loops video if audio is longer
            "-i", str(video_path),
            "-i", str(audio_path),
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-c:v", "libx264",
            "-preset", "medium",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",                # Stop at the end of the audio
            "-movflags", "+faststart",
            str(output_path),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"FFmpeg merge failed: {proc.stderr[-600:]}")
        return output_path.read_bytes()