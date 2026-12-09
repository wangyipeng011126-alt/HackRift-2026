"""Styles for the Streamlit app."""

import streamlit as st


def apply_styles() -> None:
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600&family=Playfair+Display:wght@500;600;700&display=swap');
    
    .stApp { background: #f5f0e6; color: #302a24; }
    
    h1, h2, h3 { 
        font-family: 'Playfair Display', Georgia, serif !important; 
        color: #49392d; 
    }
    
    p, label, div { 
        font-family: 'DM Sans', sans-serif; 
    }
    
    .echoes-card {
        background: #fffdf8; 
        border: 1px solid #e8ddcc; 
        border-radius: 18px;
        padding: 1.25rem; 
        box-shadow: 0 8px 24px rgba(70, 52, 34, .07);
        color: #302a24 !important; 
        margin-bottom: 1rem;
    }
    
    .echoes-question {
        background: #eee5d6; 
        border-left: 4px solid #a77b50;
        padding: 1rem 1.1rem; 
        border-radius: 8px; 
        font-size: 1.12rem;
        color: #302a24 !important;
    }
    
    .polaroid {
        background: #fff; 
        padding: 14px 14px 42px; 
        max-width: 560px;
        margin: 0 auto 2rem auto; 
        box-shadow: 0 8px 24px rgba(0,0,0,.15);
        transform: rotate(-1deg);
    }
    
    /* 确保 Polaroid 图片不会溢出 */
    .polaroid img {
        display: block;
        max-width: 100%;
        height: auto;
    }
    
    .small-note { 
        color: #76695c; 
        font-size: .9rem; 
    }
    
    /* 修复普通按钮和下载按钮的样式 */
    .stButton > button, .stDownloadButton > button {
        background: #75563d !important; 
        color: white !important; 
        border: 0 !important; 
        border-radius: 999px !important;
        padding: .65rem 1.25rem !important; 
        font-weight: 600 !important;
        width: 100%; /* 让按钮填满容器宽度，看起来更现代 */
    }
    
    .stButton > button:hover, .stDownloadButton > button:hover {
        background: #5c422f !important; 
        color: white !important; 
    }
    </style>
    """, unsafe_allow_html=True)