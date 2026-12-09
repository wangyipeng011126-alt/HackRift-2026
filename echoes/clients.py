"""DeepSeek and fal.ai client helpers."""

import os

import streamlit as st
from openai import OpenAI

from .secrets import _secret


def get_deepseek_client():
    api_key = _secret("DEEPSEEK_API_KEY")
    if not api_key:
        st.error("DeepSeek API key not found. Add DEEPSEEK_API_KEY to your secrets.")
        st.stop()
    return OpenAI(api_key=api_key, base_url="https://api.deepseek.com")


def get_fal_key():
    api_key = _secret("FAL_KEY")
    if not api_key:
        st.error("fal.ai API key not found. Add FAL_KEY to your secrets.")
        st.stop()
    # fal_client requires the key to be set as an environment variable
    os.environ["FAL_KEY"] = api_key
    return api_key