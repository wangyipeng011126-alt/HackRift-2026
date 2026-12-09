"""Global styling."""

import streamlit as st


_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600&family=Playfair+Display:wght@500;600;700&display=swap');
.stApp { background: #f5f0e6; color: #302a24; }
h1, h2, h3 { font-family: 'Playfair Display', Georgia, serif !important; color: #49392d; }
p, label, div { font-family: 'DM Sans', sans-serif; }
.echoes-card {
    background: #fffdf8; border: 1px solid #e8ddcc; border-radius: 18px;
    padding: 1.25rem; box-shadow: 0 8px 24px rgba(70, 52, 34, .07);
}
.echoes-question {
    background: #eee5d6; border-left: 4px solid #a77b50;
    padding: 1rem 1.1rem; border-radius: 8px; font-size: 1.12rem;
}
.polaroid {
    background: #fff; padding: 14px 14px 42px; max-width: 560px;
    margin: 0 auto; box-shadow: 0 8px 24px rgba(0,0,0,.15);
    transform: rotate(-1deg);
}
.small-note { color: #76695c; font-size: .9rem; }
.stButton > button {
    background: #75563d; color: white; border: 0; border-radius: 999px;
    padding: .65rem 1.25rem; font-weight: 600;
}
.stButton > button:hover { background: #5c422f; color: white; }
</style>
"""


def apply_styles() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)