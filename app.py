import base64
import os
import subprocess
import tempfile
import time
from pathlib import Path

import imageio_ffmpeg
import requests
import streamlit as st

from echoes import state
from echoes.ui import header, memory_page, photo_step, question_step, styles, transcript_step
from arkruntime import Ark  # New SDK import

st.set_page_config(
    page_title="Echoes: Your AI Memory Companion",
    page_icon="📷",
    layout="centered",
)

state.init_session_state()
styles.apply_styles()
header.render_header()

if st.session_state.show_story:
    memory_page.render_memory_page()

photo_step.render_photo_step()
question_step.render_question_step()
transcript_step.render_transcript_step()

st.markdown("---")
st.caption("Echoes is a prototype. Ask permission before recording anyone, and avoid uploading sensitive photographs or personal information without consent.")