"""Polish a transcript into a short first-person story."""


def polish_story(client, transcript: str) -> str:
    response = client.chat.completions.create(
        model="deepseek-flash",
        temperature=0.3,
        messages=[
            {"role": "system", "content": (
                "Turn the transcript into a short, warm first-person memory for a family "
                "album. Preserve the speaker's meaning, details, uncertainty and voice. "
                "Do not invent names, dates, places, relationships, events or emotions. "
                "If the transcript is already clear, make only light edits. Return only "
                "the story, in 1-3 short paragraphs."
            )},
            {"role": "user", "content": transcript},
        ],
    )
    return response.choices[0].message.content.strip()