"""Page header."""

import streamlit as st


def render_header() -> None:
    st.markdown("<div style='text-align:center; padding: 1.2rem 0 .5rem'>", unsafe_allow_html=True)
    st.markdown("# Echoes")
    st.markdown("### Every photo holds a story. Every voice deserves to be remembered.")
    st.markdown("<p class='small-note'>A gentle AI companion for preserving family memories.</p></div>", unsafe_allow_html=True)