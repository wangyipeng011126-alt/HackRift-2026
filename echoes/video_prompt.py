"""Turn the written memory into a visual direction for the video model."""

from .config import SEEDANCE_PROMPT

VISUAL_DIRECTION_PROMPT = (
    "You are directing a short, slow cinematic animation of a single old family "
    "photograph. The photo itself is the only visual reference.\n"
    "Below is the story the person told about the photograph. Write ONE sentence "
    "(max 35 words) describing gentle camera movement and small, plausible motion "
    "that suits the moment being described — for example a breeze, a smile, "
    "light shifting, a slow push in.\n"
    "Rules: describe only motion, camera and light. Do not describe new people, "
    "objects or events that are not in the photograph. Do not quote the story. "
    "Do not mention music, text or narration. Return only the sentence."
)


def build_video_prompt(story: str | None, client=None) -> str:
    """Compose the Seedance prompt: story-specific motion on top of the base rules.

    Falls back to :data:`SEEDANCE_PROMPT` if there is no story or the model is
    unavailable, so video generation never fails because of prompt building.
    """
    direction = _visual_direction(story, client) if story and client else None
    if not direction:
        return SEEDANCE_PROMPT
    return f"{direction.rstrip('.')}. {SEEDANCE_PROMPT}"


def _visual_direction(story: str, client) -> str | None:
    try:
        response = client.chat.completions.create(
            model="deepseek-flash",
            temperature=0.4,
            messages=[
                {"role": "system", "content": VISUAL_DIRECTION_PROMPT},
                {"role": "user", "content": story},
            ],
        )
        direction = (response.choices[0].message.content or "").strip()
    except Exception:
        return None
    direction = direction.strip().strip('"').strip()
    if not direction or len(direction) > 400:
        return None
    return direction
