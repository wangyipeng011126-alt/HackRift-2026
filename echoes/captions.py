"""Turn a recording transcript into timed captions (WebVTT / SRT).

DeepSeek's ASR returns only ``text`` and ``duration_ms`` — no word or segment
timings — so cue times are synthesised by spreading the narration duration
across cues in proportion to their length. Cue *text* is lightly cleaned by an
LLM so the captions read like speech rather than a raw dictation dump.
"""

import re
from dataclasses import dataclass

MAX_CHARS_PER_LINE = 42
MAX_LINES_PER_CUE = 2
MAX_CUE_CHARS = MAX_CHARS_PER_LINE * MAX_LINES_PER_CUE

MIN_CUE_SECONDS = 1.2
FALLBACK_CHARS_PER_SECOND = 14.0

CLEANING_PROMPT = (
    "You are preparing captions for a video that plays a person's own voice "
    "recording. Lightly clean the transcript below.\n"
    "Rules:\n"
    "- Keep the speaker's exact words and order. Do not rewrite, summarise, "
    "shorten, add or reorder content.\n"
    "- Remove only verbal filler and false starts: 'um', 'uh', 'er', 'ah', "
    "'like' used as filler, 'you know', repeated words and restarted phrases.\n"
    "- Add normal sentence punctuation and capitalisation so the captions read "
    "smoothly. Break long run-on speech into sentences.\n"
    "- Keep the first person and the speaker's own phrasing, dialect and "
    "vocabulary. Do not translate.\n"
    "- Return only the cleaned text, with no preamble, quotes or commentary."
)


@dataclass(frozen=True)
class Cue:
    start: float
    end: float
    text: str


# --------------------------------------------------------------------------- #
# Cleaning
# --------------------------------------------------------------------------- #

def clean_transcript(client, transcript: str) -> str:
    """Lightly clean a raw transcript for use as caption text."""
    transcript = (transcript or "").strip()
    if not transcript:
        return ""
    response = client.chat.completions.create(
        model="deepseek-flash",
        temperature=0.2,
        messages=[
            {"role": "system", "content": CLEANING_PROMPT},
            {"role": "user", "content": transcript},
        ],
    )
    cleaned = (response.choices[0].message.content or "").strip()
    return _strip_wrapping_quotes(cleaned) or transcript


def _strip_wrapping_quotes(text: str) -> str:
    for opening, closing in (('"', '"'), ("'", "'"), ("“", "”")):
        if len(text) > 1 and text.startswith(opening) and text.endswith(closing):
            return text[1:-1].strip()
    return text


# --------------------------------------------------------------------------- #
# Cue splitting
# --------------------------------------------------------------------------- #

_SENTENCE_END = re.compile(r"(?<=[.!?…])\s+")
_CLAUSE_END = re.compile(r"(?<=[,;:—])\s+")


def split_into_cues(text: str, duration_seconds: float | None = None) -> list[str]:
    """Split caption text into cue-sized chunks of at most ``MAX_CUE_CHARS``."""
    text = " ".join((text or "").split())
    if not text:
        return []

    chunks: list[str] = []
    for sentence in _SENTENCE_END.split(text):
        sentence = sentence.strip()
        if not sentence:
            continue
        if len(sentence) <= MAX_CUE_CHARS:
            chunks.append(sentence)
        else:
            chunks.extend(_split_long_sentence(sentence))
    return _merge_short_chunks(chunks, _min_chars(text, duration_seconds))


def _split_long_sentence(sentence: str) -> list[str]:
    """Break an over-long sentence at clause boundaries, then at words."""
    pieces: list[str] = []
    buffer = ""
    for clause in _CLAUSE_END.split(sentence):
        clause = clause.strip()
        if not clause:
            continue
        if len(clause) > MAX_CUE_CHARS:
            if buffer:
                pieces.append(buffer)
                buffer = ""
            pieces.extend(_split_by_words(clause))
            continue
        candidate = f"{buffer} {clause}".strip() if buffer else clause
        if len(candidate) <= MAX_CUE_CHARS:
            buffer = candidate
        else:
            pieces.append(buffer)
            buffer = clause
    if buffer:
        pieces.append(buffer)
    return pieces


def _split_by_words(text: str) -> list[str]:
    pieces: list[str] = []
    buffer = ""
    for word in text.split():
        candidate = f"{buffer} {word}".strip() if buffer else word
        if len(candidate) > MAX_CUE_CHARS:
            if buffer:
                pieces.append(buffer)
            buffer = word
        else:
            buffer = candidate
    if buffer:
        pieces.append(buffer)
    return [p for p in pieces if p]


def _min_chars(text: str, duration_seconds: float | None) -> int:
    """Character count of narration spoken in ``MIN_CUE_SECONDS``."""
    chars_per_second = FALLBACK_CHARS_PER_SECOND
    if duration_seconds and duration_seconds > 0:
        chars_per_second = len(text) / duration_seconds
    return int(MIN_CUE_SECONDS * chars_per_second)


def _merge_short_chunks(chunks: list[str], min_chars: int) -> list[str]:
    """Fold cues that would flash past too quickly into a neighbour."""
    merged: list[str] = []
    for chunk in chunks:
        if merged and len(chunk) < min_chars and len(merged[-1]) + 1 + len(chunk) <= MAX_CUE_CHARS:
            merged[-1] = f"{merged[-1]} {chunk}"
        else:
            merged.append(chunk)
    return merged


# --------------------------------------------------------------------------- #
# Timing
# --------------------------------------------------------------------------- #

def build_cues(text: str, duration_seconds: float | None) -> list[Cue]:
    """Lay cue text onto the narration timeline, weighted by character count."""
    duration = duration_seconds if duration_seconds and duration_seconds > 0 else None
    chunks = split_into_cues(text, duration)
    if not chunks:
        return []
    if duration is None:
        duration = len(" ".join(chunks)) / FALLBACK_CHARS_PER_SECOND

    weights = [max(len(chunk), 1) for chunk in chunks]
    total_weight = sum(weights)

    cues: list[Cue] = []
    cursor = 0.0
    for index, (chunk, weight) in enumerate(zip(chunks, weights)):
        end = duration if index == len(chunks) - 1 else cursor + duration * weight / total_weight
        cues.append(Cue(start=cursor, end=end, text=chunk))
        cursor = end
    return cues


def wrap_cue_text(text: str) -> str:
    """Soft-wrap a cue onto at most two display lines."""
    if len(text) <= MAX_CHARS_PER_LINE:
        return text
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip() if current else word
        if len(candidate) <= MAX_CHARS_PER_LINE:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    if len(lines) <= MAX_LINES_PER_CUE:
        return "\n".join(lines)
    # Re-balance over-long text across the allowed number of lines.
    target = max(len(text) // MAX_LINES_PER_CUE + 1, MAX_CHARS_PER_LINE)
    lines, current = [], ""
    for word in words:
        candidate = f"{current} {word}".strip() if current else word
        if len(candidate) <= target or not lines and len(current) < target:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return "\n".join(lines)


# --------------------------------------------------------------------------- #
# Serialisation
# --------------------------------------------------------------------------- #

def _timestamp(seconds: float, decimal_separator: str = ".") -> str:
    total_ms = int(round(max(seconds, 0.0) * 1000))
    hours, remainder = divmod(total_ms, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    whole_seconds, milliseconds = divmod(remainder, 1000)
    return f"{hours:02d}:{minutes:02d}:{whole_seconds:02d}{decimal_separator}{milliseconds:03d}"


def cues_to_vtt(cues: list[Cue]) -> str:
    if not cues:
        return ""
    blocks = ["WEBVTT", ""]
    for cue in cues:
        blocks.append(f"{_timestamp(cue.start)} --> {_timestamp(cue.end)}")
        blocks.append(wrap_cue_text(cue.text))
        blocks.append("")
    return "\n".join(blocks)


def cues_to_srt(cues: list[Cue]) -> str:
    if not cues:
        return ""
    blocks: list[str] = []
    for index, cue in enumerate(cues, start=1):
        blocks.append(str(index))
        blocks.append(
            f"{_timestamp(cue.start, ',')} --> {_timestamp(cue.end, ',')}"
        )
        blocks.append(wrap_cue_text(cue.text))
        blocks.append("")
    return "\n".join(blocks)


# --------------------------------------------------------------------------- #
# Orchestration
# --------------------------------------------------------------------------- #

@dataclass(frozen=True)
class Captions:
    text: str
    vtt: str
    srt: str


def build_captions(text: str, duration_ms: int | None) -> Captions:
    """Build caption files from already-cleaned text and the narration length."""
    duration_seconds = duration_ms / 1000 if duration_ms else None
    cues = build_cues(text, duration_seconds)
    return Captions(text=text, vtt=cues_to_vtt(cues), srt=cues_to_srt(cues))
