"""
Voice output for the chatbot, using Google Translate TTS through gTTS.

Why this exists: Windows ships no Kannada text-to-speech voice at all, so the
browser's speechSynthesis hands a Kannada reply to an English voice and reads
nothing. gTTS needs no API key and covers en, kn and hi, so the farmer hears
the answer in their own language. It does need an internet connection.
"""

import io
from functools import lru_cache
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field

from backend.auth import get_current_user
from backend.models_db import User

router = APIRouter()

MAX_SPEECH_CHARS = 1000
AUDIO_MIME = "audio/mpeg"


class SpeakInput(BaseModel):
    text: str = Field(..., min_length=1, max_length=MAX_SPEECH_CHARS)
    language: Literal["en", "kn", "hi"] = "en"


@lru_cache(maxsize=32)
def _synthesise(language: str, text: str) -> bytes:
    """
    Cached because the knowledge base only has a fixed set of answers, so a
    farmer who asks the same question twice should not pay for synthesis twice.
    """
    from gtts import gTTS

    buffer = io.BytesIO()
    gTTS(text=text, lang=language).write_to_fp(buffer)
    return buffer.getvalue()


@router.post("/api/chat/speak")
def speak(
    payload: SpeakInput,
    current_user: User = Depends(get_current_user),
):
    text = payload.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Nothing to read aloud.")

    try:
        audio = _synthesise(payload.language, text)
    except Exception:
        # No network, or Google rate limited us. The text reply is still on
        # screen, so the frontend falls back to the browser voice instead.
        raise HTTPException(
            status_code=502,
            detail="Voice synthesis is unavailable right now. Please read the text reply.",
        )

    return Response(
        content=audio,
        media_type=AUDIO_MIME,
        headers={"Cache-Control": "no-store"},
    )