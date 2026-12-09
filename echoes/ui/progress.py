"""Clickable journey indicator for the four-step flow.

Each step is a real button, so the user can step back and change an earlier
answer instead of starting over. The rail is pinned to the left of the viewport on
wide screens and docks to the top of the page on narrow ones (see styles.py).
"""

import streamlit as st

STEPS = ("Photograph", "Voice", "Story", "Film")


def current_stage() -> int:
    """Return the active step index (0-based)."""
    session = st.session_state
    if not session.get("photo_bytes") or not session.get("question"):
        # Asking the question belongs to the photograph step.
        return 0
    if not session.get("transcript"):
        return 1
    if not session.get("show_story"):
        return 2
    return 3


def _reachable(step: int) -> bool:
    """A step can be revisited once its work exists."""
    session = st.session_state
    if step <= 1:
        return True
    if step == 2:
        return bool(session.get("transcript"))
    return bool(session.get("story") and session.get("transcript"))


def _goto(step: int) -> None:
    st.session_state.show_story = step == 3
    st.rerun()


def render_steps() -> None:
    active = current_stage()

    # The active step is highlighted by key, so the styling stays in CSS.
    css = (
        "<style>.st-key-journey_nav .st-key-journey_%d button {"
        "color:#49392d !important; font-weight:700 !important;"
        "}</style>" % active
    )
    st.markdown(css, unsafe_allow_html=True)

    with st.container(key="journey_nav"):
        st.markdown("<span class='echoes-rail-title'>Journey</span>", unsafe_allow_html=True)
        for index, label in enumerate(STEPS):
            if index < active:
                marker = "\u2713"      # done
            elif index == active:
                marker = "\u25cf"      # here now
            else:
                marker = str(index + 1)

            if st.button(
                f"{marker}\u2002{label}",
                key=f"journey_{index}",
                disabled=not _reachable(index),
                help=f"Go back to {label}" if index < active else None,
            ):
                _goto(index)
