"""Read secrets from Streamlit or the environment."""

import os

import streamlit as st


def _secret(name: str):
    val = None
    try:
        val = st.secrets.get(name)
    except Exception:
        pass
    return val or os.getenv(name)