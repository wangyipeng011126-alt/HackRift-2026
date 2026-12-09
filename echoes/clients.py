"""DeepSeek and BytePlus Ark client helpers."""

import streamlit as st
from openai import OpenAI
from arkruntime import Ark

from .secrets import _secret


def get_deepseek_client():
    api_key = _secret("DEEPSEEK_API_KEY")
    if not api_key:
        st.error("DeepSeek API key not found. Add DEEPSEEK_API_KEY to your secrets.")
        st.stop()
    return OpenAI(api_key=api_key, base_url="https://api.deepseek.com")


def get_ark_client():
    """Initialize and return the BytePlus Ark client (International)."""
    api_key = _secret("ARK_API_KEY")
    if not api_key:
        st.error("BytePlus ARK_API_KEY not found. Add ARK_API_KEY to your secrets.")
        st.stop()
    
    # 国际站专属 Base URL
    return Ark(
        api_key=api_key,
        base_url="https://ark.ap-southeast.bytepluses.com/api/v3"
    )