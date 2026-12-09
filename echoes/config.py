"""Configuration values for Echoes."""

import os

# Base prompt used for image-to-video generation. The story-specific visual
# direction is composed on top of this in ``echoes/video_prompt.py``.
SEEDANCE_PROMPT = (
    "A gentle, cinematic slow-motion shot of this family photograph. "
    "Warm nostalgic lighting, soft film grain, subtle parallax and depth. "
    "Preserve the original appearance, faces and scene of the people in the photo. "
    "Do not add new people, change identities, or alter the setting."
)

# ByteDance Seedance models available on BytePlus ModelArk (International).
VIDEO_MODEL_PRO = "seedance-1-0-pro-250528"
VIDEO_MODEL_FAST = "seedance-1-0-pro-fast-251015"

# Override without touching code, e.g. for a cheap test run:
#   ECHOES_VIDEO_MODEL=seedance-1-0-pro-fast-251015 streamlit run app.py
VIDEO_MODEL_ID = os.getenv("ECHOES_VIDEO_MODEL", VIDEO_MODEL_PRO)

# Sent with every generation request. `watermark: False` keeps the demo clean;
# if the account plan rejects it the request is retried without it.
VIDEO_MODEL_PARAMS: dict = {"watermark": False}
