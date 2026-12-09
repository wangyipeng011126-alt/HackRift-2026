"""BytePlus Ark video generation and ffmpeg narration merge."""

import subprocess
import tempfile
import time
from pathlib import Path

import imageio_ffmpeg
import requests

from .clients import get_ark_client
from .config import SEEDANCE_PROMPT
from .media import audio_extension, image_to_data_url


def generate_video_with_ark(image_bytes: bytes, mime_type: str) -> bytes:
    """
    Generate a video using ByteDance-Seedance-1.0-pro via BytePlus ModelArk.
    """
    client = get_ark_client()
    data_url = image_to_data_url(image_bytes, mime_type)

    # 使用国际站准确的模型 ID
    model_id = "seedance-1-0-pro-250528"

    # 1. 创建视频生成任务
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

    # 2. 轮询任务状态 (视频生成需要时间)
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
            time.sleep(5)  # 每 5 秒检查一次状态

    # 3. 下载生成的视频
    video_resp = requests.get(video_url, timeout=180)
    video_resp.raise_for_status()
    return video_resp.content


def merge_video_with_narration(video_bytes: bytes, audio_bytes: bytes, audio_type: str | None) -> bytes:
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    ext = audio_extension(audio_type)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        video_path  = tmp / "ark_video.mp4" # 修改了这里的文件名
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