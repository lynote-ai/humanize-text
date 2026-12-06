"""Translation engines: Google Translate and Niutrans."""

import httpx

from .retry import retry_with_backoff
from deep_translator import GoogleTranslator


def google_translate(text: str, source: str, target: str) -> str:
    """Translate text using Google Translate.

    Args:
        text: Text to translate.
        source: Source language code.
        target: Target language code.

    Returns:
        Translated text.
    """
    translator = GoogleTranslator(source=source, target=target)

    # Handle long texts by chunking (Google has ~5000 char limit)
    if len(text) > 4500:
        chunks = _split_text(text, max_len=4500)
        return " ".join(translator.translate(chunk) for chunk in chunks)

    return translator.translate(text)


def niutrans_translate(text: str, source: str, target: str, api_key: str) -> str:
    """Translate text using Niutrans API.

    Args:
        text: Text to translate.
        source: Source language code.
        target: Target language code.
        api_key: Niutrans API key.

    Returns:
        Translated text.
    """
    def _call():
        resp = httpx.post(
            "https://api.niutrans.com/NiuTransServer/translation",
            json={
                "from": source,
                "to": target,
                "apikey": api_key,
                "src_text": text,
            },
            timeout=60,
        )
        resp.raise_for_status()
        return resp.json()

    data = retry_with_backoff(_call)

    if "tgt_text" in data:
        return data["tgt_text"]
    elif "error_msg" in data:
        raise RuntimeError(f"Niutrans error: {data['error_msg']}")
    else:
        raise RuntimeError(f"Unexpected Niutrans response: {data}")


def _hard_split(sentence: str, max_len: int) -> list[str]:
    """Split one over-long sentence at word boundaries."""
    if len(sentence) <= max_len:
        return [sentence]
    if not sentence.strip():
        return [sentence[i:i + max_len] for i in range(0, len(sentence), max_len)]
    pieces = []
    current = ""
    for word in sentence.split():
        extra = len(word) + (1 if current else 0)
        if len(current) + extra > max_len:
            if current:
                pieces.append(current)
            while len(word) > max_len:
                pieces.append(word[:max_len])
                word = word[max_len:]
            current = word
        else:
            current = f"{current} {word}" if current else word
    if current:
        pieces.append(current)
    return pieces if pieces else [sentence]

def _split_text(text: str, max_len: int = 4500) -> list[str]:
    """Split text into chunks at sentence boundaries."""
    import re
    sentences = re.split(r'(?<=[.!?。！？])\s+', text)
    # Break any over-long sentence into smaller pieces first.
#     Normal sentences are returned unchanged, so normal text is unchanged.
    sentences = [piece for sentence in sentences for piece in _hard_split(sentence, max_len)]
    chunks = []
    current = ""

    for sentence in sentences:
        if len(current) + len(sentence) + 1 > max_len:
            if current:
                chunks.append(current)
            current = sentence
        else:
            current = f"{current} {sentence}".strip()

    if current:
        chunks.append(current)

    return chunks if chunks else [text]
