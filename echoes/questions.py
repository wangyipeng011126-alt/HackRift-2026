"""Generate one memory question from a photograph."""

from .media import image_to_data_url


def generate_memory_question(client, image_bytes: bytes, mime_type: str) -> str:
    data_url = image_to_data_url(image_bytes, mime_type)
    response = client.chat.completions.create(
        model="deepseek-flash",
        temperature=0.7,
        messages=[
            {"role": "system", "content": (
                "You are a warm, patient and curious grandchild helping an older adult "
                "share a memory. Look carefully at the photograph, but do not assume you "
                "know the people, place, date, relationships, or events shown. Ask exactly "
                "ONE open-ended, specific, gentle question that could spark a happy or "
                "meaningful memory. Keep it under 2 sentences. Do not say 'In this photo'. "
                "Do not pressure the person to remember; it is okay if they do not remember."
            )},
            {"role": "user", "content": [
                {"type": "text", "text": "Please suggest one thoughtful question about this photograph."},
                {"type": "image_url", "image_url": {"url": data_url, "detail": "high"}},
            ]},
        ],
    )
    return response.choices[0].message.content.strip()