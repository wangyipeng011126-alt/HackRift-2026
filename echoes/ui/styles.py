"""Styles for the Streamlit app."""

import base64

import streamlit as st


def render_polaroid(photo_bytes: bytes, mime_type: str | None, compact: bool = False) -> None:
    """Render a photo inside the CSS polaroid frame.

    ``compact`` shrinks it to a thumbnail, so the step that follows stays visible
    without scrolling once the photograph has been dealt with.
    """
    b64_img = base64.b64encode(photo_bytes).decode("utf-8")
    modifier = " is-compact" if compact else ""
    st.markdown(
        f"""
        <div class='polaroid{modifier} echoes-rise'>
            <img src="data:{mime_type or 'image/jpeg'};base64,{b64_img}" />
        </div>
        """,
        unsafe_allow_html=True,
    )


def apply_styles() -> None:
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600&family=Playfair+Display:wght@500;600;700&display=swap');

    .stApp { background: #f5f0e6; color: #302a24; }
    .block-container { padding-top: 2.5rem; padding-bottom: 4rem; }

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
        line-height: 1.65;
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
        transition: transform .5s ease, box-shadow .5s ease;
    }
    .polaroid.is-compact {
        max-width: 230px;
        margin: 0 0 1.2rem 0;
        padding: 8px 8px 22px;
        transform: none;
    }
    .polaroid:hover {
        transform: rotate(0deg) translateY(-2px);
        box-shadow: 0 14px 34px rgba(0,0,0,.18);
    }
    .polaroid img {
        display: block;
        max-width: 100%;
        height: auto;
    }

    .small-note {
        color: #76695c;
        font-size: .9rem;
    }

    /* ---------- journey indicator (pinned to the left) ---------- */
    /* ---------- journey navigation (real buttons, so steps are clickable) ---------- */
    .st-key-journey_nav {
        position: fixed;
        left: max(1.25rem, calc((100vw - 1150px) / 2));
        top: 50%;
        transform: translateY(-50%);
        z-index: 40;
        width: 8.5rem;
        gap: .05rem;
        padding-left: .55rem;
    }
    /* the vertical rule that ties the steps together */
    .st-key-journey_nav::before {
        content: "";
        position: absolute;
        left: 0;
        top: .35rem;
        bottom: .35rem;
        width: 2px;
        border-radius: 2px;
        background: linear-gradient(#e2d6bf, #d9c9ad 55%, #e2d6bf);
    }
    .st-key-journey_nav [data-testid="stElementContainer"] { margin: 0; }
    /* the title floats above the rail and must not add a row */
    .st-key-journey_nav [data-testid="stElementContainer"]:has(.echoes-rail-title) { height: 0; }
    .echoes-rail-title {
        position: absolute;
        top: -1.45rem;
        left: .55rem;
        color: #8b7c6c;
        font-size: .66rem;
        font-weight: 600;
        letter-spacing: .16em;
        text-transform: uppercase;
    }
    /* descendant, not child: a button with a tooltip is wrapped in an extra span.
       Two classes keep these rules ahead of the global .stButton > button rule. */
    .st-key-journey_nav .stButton button {
        background: transparent !important;
        color: #8b7c6c !important;
        border: 0 !important;
        border-radius: 9px !important;
        box-shadow: none !important;
        padding: .42rem .45rem !important;
        min-height: 0 !important;
        height: auto !important;
        width: 100% !important;
        display: flex !important;
        justify-content: flex-start !important;
        align-items: center !important;
        text-align: left !important;
        line-height: 1.5 !important;
        font-size: .8rem !important;
        font-weight: 500 !important;
        letter-spacing: .01em !important;
        white-space: nowrap !important;
        font-variant-numeric: tabular-nums;
        transition: color .3s ease, background .3s ease;
    }
    .st-key-journey_nav .stButton button p,
    .st-key-journey_nav .stButton button div {
        font-size: .8rem !important;
        font-weight: inherit !important;
        letter-spacing: inherit !important;
        color: inherit !important;
        white-space: nowrap !important;
        margin: 0 !important;
    }
    .st-key-journey_nav .stButton button:hover:not(:disabled) {
        background: rgba(167, 123, 80, .12) !important;
        color: #49392d !important;
    }
    .st-key-journey_nav .stButton button:disabled,
    .st-key-journey_nav .stButton button:disabled p {
        color: #b3a692 !important;
        opacity: 1 !important;
        cursor: default;
    }
    .st-key-journey_nav .stButton button:focus:not(:active) {
        border: 0 !important;
        box-shadow: none !important;
    }

    @media (min-width: 1101px) {
        @keyframes echoes-rail-in {
            from { opacity: 0; transform: translate(-6px, -50%); }
            to   { opacity: 1; transform: translate(0, -50%); }
        }
        .st-key-journey_nav { animation: echoes-rail-in .5s ease both; }
    }

    /* narrow screens: dock to the top and stick while scrolling */
    @media (max-width: 1100px) {
        .st-key-journey_nav {
            position: sticky;
            top: .35rem;
            left: auto;
            transform: none;
            flex-direction: row;
            align-items: center;
            width: fit-content;
            max-width: 100%;
            gap: 0;
            margin: 0 0 1.1rem;
            padding: .3rem .45rem;
            overflow-x: auto;
            scrollbar-width: none;
            background: rgba(245, 240, 230, .95);
            backdrop-filter: blur(8px);
            border: 1px solid #e8ddcc;
            border-radius: 999px;
            z-index: 60;
        }
        .st-key-journey_nav::before,
        .st-key-journey_nav [data-testid="stElementContainer"]:has(.echoes-rail-title) { display: none; }
        .st-key-journey_nav [data-testid="stElementContainer"] { width: auto; flex: 0 0 auto; }
        .st-key-journey_nav .stButton button { width: auto !important; padding: .26rem .5rem !important; }
        .st-key-journey_nav .stButton button p { font-size: .74rem !important; }
    }

    /* ---------- loading affordances ---------- */
    @keyframes echoes-pulse {
        0%, 100% { opacity: .35; transform: scale(.8); }
        50%      { opacity: 1;   transform: scale(1.25); }
    }
    @keyframes echoes-shimmer {
        0%   { background-position: -480px 0; }
        100% { background-position: 480px 0; }
    }
    @keyframes echoes-rise {
        from { opacity: 0; transform: translateY(6px); }
        to   { opacity: 1; transform: translateY(0); }
    }
    .echoes-rise { animation: echoes-rise .45s ease both; }

    .echoes-skeleton {
        border-radius: 14px;
        border: 1px solid #e8ddcc;
        background: linear-gradient(90deg, #f5eddf 0%, #fffdf8 45%, #f5eddf 90%);
        background-size: 480px 100%;
        animation: echoes-shimmer 1.5s linear infinite;
    }
    .echoes-skeleton.is-frame { aspect-ratio: 16 / 9; margin-bottom: 1rem; }
    .echoes-skeleton.is-line  { height: .85rem; margin-bottom: .55rem; }
    .echoes-skeleton.is-line:last-child { width: 62%; }

    .echoes-loading {
        display: inline-flex;
        align-items: center;
        gap: .5rem;
        color: #76695c;
        font-size: .9rem;
    }
    .echoes-loading span {
        width: .45rem;
        height: .45rem;
        border-radius: 50%;
        background: #a77b50;
        animation: echoes-pulse 1.2s ease-in-out infinite;
    }
    .echoes-loading span:nth-child(2) { animation-delay: .18s; }
    .echoes-loading span:nth-child(3) { animation-delay: .36s; }

    /* ---------- inputs ---------- */
    .stTextArea textarea, .stTextInput input {
        background: #fffdf8 !important;
        border: 1px solid #e8ddcc !important;
        border-radius: 14px !important;
        color: #302a24 !important;
        font-size: .97rem !important;
        line-height: 1.6 !important;
    }
    .stTextArea textarea:focus, .stTextInput input:focus {
        border-color: #a77b50 !important;
        box-shadow: 0 0 0 3px rgba(167,123,80,.15) !important;
    }

    [data-testid="stFileUploaderDropzone"] {
        background: #fffdf8;
        border: 1.5px dashed #d8c8ae;
        border-radius: 18px;
        transition: border-color .3s ease, background .3s ease;
    }
    [data-testid="stFileUploaderDropzone"]:hover {
        border-color: #a77b50;
        background: #fdf8f0;
    }

    [data-testid="stAudioInput"] { border-radius: 18px; }

    /* ---------- buttons ---------- */
    .stButton > button, .stDownloadButton > button {
        background: #75563d !important;
        color: white !important;
        border: 0 !important;
        border-radius: 999px !important;
        padding: .65rem 1.25rem !important;
        font-weight: 600 !important;
        width: 100%;
        transition: background .25s ease, transform .15s ease, box-shadow .25s ease;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        background: #5c422f !important;
        color: white !important;
        transform: translateY(-1px);
        box-shadow: 0 8px 18px rgba(92,66,47,.22);
    }
    .stButton > button:active { transform: translateY(0); }

    .stDownloadButton > button {
        background: #fffdf8 !important;
        color: #75563d !important;
        border: 1.5px solid #d8c8ae !important;
    }
    .stDownloadButton > button:hover {
        background: #f3ead9 !important;
        color: #49392d !important;
    }

    /* ---------- streamlit status / progress polish ---------- */
    [data-testid="stStatusWidget"] {
        border-radius: 16px;
        border-color: #e8ddcc;
    }
    [data-testid="stProgress"] > div > div > div > div {
        background-image: linear-gradient(90deg, #a77b50, #75563d);
    }

    hr { border-color: #e8ddcc; }

    .echoes-divider {
        display: flex;
        align-items: center;
        gap: .8rem;
        color: #a3937f;
        font-size: .78rem;
        letter-spacing: .14em;
        text-transform: uppercase;
        margin: 2rem 0 1.2rem;
    }
    .echoes-divider::before, .echoes-divider::after {
        content: "";
        flex: 1;
        height: 1px;
        background: #e2d6bf;
    }
    </style>
    """, unsafe_allow_html=True)
