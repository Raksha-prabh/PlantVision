"""
backend/chatbot.py
Multilingual chatbot assistant for PlantVision (English / Kannada / Hindi).

Approach: offline retrieval over the intent knowledge base in
backend/knowledge_base.py. Every intent contributes one document made of all of
its paraphrases across the three languages, so a question typed in Kannada
retrieves the Kannada answer even though the index itself is language agnostic.

Similarity is a weighted combination of two TF-IDF vectorisers:
  * word n-grams   - strong for English where the query words match the KB words
  * char n-grams   - strong for Kannada and Hindi, which have no spaces and
                     where farmers often type with spelling mistakes

No network access and no API key are required at query time, so the assistant
keeps working during a demo or in a village with no internet connection.

This file defines a FastAPI router; it gets included into backend/main.py the
same way weather_soil.py and yield_predictor.py are.
"""

import json
import re
import unicodedata
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel
from sqlalchemy.orm import Session

from backend.auth import get_current_user
from backend.database import get_db
from backend.knowledge_base import (
    FALLBACK_ANSWERS,
    GREETING_ANSWERS,
    GREETING_KEYWORDS,
    INTENTS,
    LANGUAGES,
    LANGUAGE_NAMES,
)
from backend.models_db import ChatMessage, PredictionRecord, User

router = APIRouter()

MATCH_THRESHOLD = 0.18
STRONG_MATCH_THRESHOLD = 0.25
GREETING_THRESHOLD = 0.55
KEYWORD_WEIGHT = 0.30
DEFAULT_LANGUAGE = "en"
MAX_SUGGESTIONS = 3
HISTORY_LIMIT = 50
RECORD_LIMIT = 5
# Retrieved answers below this fused score are surfaced to the farmer as
# uncertain; measured accepted answers sit around 0.5-0.6, unmatched queries
# below 0.13, so this cleanly separates the two.
LOW_CONFIDENCE_THRESHOLD = 0.35

# Phrases that clearly ask about the farmer's OWN data rather than general
# agronomy. Deliberately specific ("my last", "my scan") so that a question such
# as "my jasmine leaves have rust" still gets the general rust-treatment answer
# with the personal note appended, instead of being swallowed by the history
# summary.
PERSONAL_CUES = {
    "en": ["my last", "last scan", "my scan", "my scans", "my report",
           "my reports", "my history", "my results", "show me my",
           "what did i", "did i", "have i", "my records", "my previous"],
    "kn": ["ನನ್ನ ಕೊನೆಯ", "ನನ್ನ ವರದಿ", "ನನ್ನ ಇತಿಹಾಸ", "ನನ್ನ ಫಲಿತಾಂಶ",
           "ನನ್ನ ಸ್ಕ್ಯಾನ್", "ನನ್ನ ಮಾಹಿತಿ", "ನನ್ನ ಹಿಂದಿನ"],
    "hi": ["मेरा पिछला", "मेरी पिछली", "मेरी रिपोर्ट", "मेरा इतिहास",
           "मेरे परिणाम", "मेरा स्कैन", "मेरी जानकारी", "मेरा पुराना"],
}

DISEASE_LABELS = {
    "en": {"healthy": "healthy", "rust": "rust", "multiple": "multiple diseases"},
    "kn": {"healthy": "ಆರೋಗ್ಯಕರ", "rust": "ಗಂಟೆ ರೋಗ", "multiple": "ಬಹು ರೋಗ"},
    "hi": {"healthy": "स्वस्थ", "rust": "रतुआ", "multiple": "कई रोग"},
}

HISTORY_UI = {
    "en": {
        "header": "Here is a summary of your recent activity:",
        "disease": "• {date}: leaf scan detected {disease} ({confidence}% confidence).",
        "yield": "• {date}: yield estimate {week} kg per plant per week ({month} kg per month).",
        "footer": "You can upload a new leaf photo on the Disease Detection page or run "
                  "a fresh estimate on the Yield Prediction page.",
        "empty": "I do not have any disease scans or yield predictions for your account "
                 "yet. Upload a leaf photo on the Disease Detection page and I will be "
                 "able to talk about your own plants.",
        "note": "By the way, your most recent leaf scan on {date} detected {disease} "
                "({confidence}% confidence).",
        "note_yield": "By the way, your most recent yield estimate on {date} was "
                      "{week} kg per plant per week.",
    },
    "kn": {
        "header": "ನಿಮ್ಮ ಇತ್ತೀಚಿನ ಚಟುವಟಿಕೆಯ ಸಾರಾಂಶ ಇಲ್ಲಿದೆ:",
        "disease": "• {date}: ಎಲೆ ಸ್ಕ್ಯಾನ್‌ನಲ್ಲಿ {disease} ಪತ್ತೆಯಾಗಿದೆ ({confidence}% ವಿಶ್ವಾಸ).",
        "yield": "• {date}: ಇಳುವರಿ ಅಂದಾಜು ಪ್ರತಿ ಸಸ್ಯಕ್ಕೆ ವಾರಕ್ಕೆ {week} ಕೆಜಿ (ತಿಂಗಳಿಗೆ {month} ಕೆಜಿ).",
        "footer": "ಹೊಸ ಎಲೆಯ ಫೋಟೋವನ್ನು ರೋಗ ಪತ್ತೆ ಪುಟದಲ್ಲಿ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ ಅಥವಾ "
                  "ಇಳುವರಿ ನಿರ್ಣಯ ಪುಟದಲ್ಲಿ ಹೊಸ ಅಂದಾಜು ಮಾಡಿ.",
        "empty": "ನಿಮ್ಮ ಖಾತೆಗೆ ಇನ್ನೂ ಯಾವುದೇ ರೋಗ ಸ್ಕ್ಯಾನ್ ಅಥವಾ ಇಳುವರಿ ಅಂದಾಜು ಇಲ್ಲ. "
                 "ರೋಗ ಪತ್ತೆ ಪುಟದಲ್ಲಿ ಎಲೆಯ ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ, ನಂತರ ನಿಮ್ಮ ಸಸ್ಯಗಳ "
                 "ಬಗ್ಗೆ ನಾನು ಮಾತನಾಡಬಲ್ಲೆ.",
        "note": "ಆಮೇಲೆ, {date} ರಂದು ನಿಮ್ಮ ಇತ್ತೀಚಿನ ಎಲೆ ಸ್ಕ್ಯಾನ್‌ನಲ್ಲಿ {disease} "
                "({confidence}% ವಿಶ್ವಾಸ) ಪತ್ತೆಯಾಗಿದೆ.",
        "note_yield": "ಆಮೇಲೆ, {date} ರಂದು ನಿಮ್ಮ ಇತ್ತೀಚಿನ ಇಳುವರಿ ಅಂದಾಜು ಪ್ರತಿ ಸಸ್ಯಕ್ಕೆ "
                      "ವಾರಕ್ಕೆ {week} ಕೆಜಿ ಆಗಿತ್ತು.",
    },
    "hi": {
        "header": "आपकी हाल की गतिविधि का सारांश यह है:",
        "disease": "• {date}: पत्ती स्कैन में {disease} पाया गया ({confidence}% विश्वास)।",
        "yield": "• {date}: उपज अनुमान प्रति पौधा प्रति सप्ताह {week} किग्रा (प्रति माह {month} किग्रा)।",
        "footer": "आप रोग पहचान पेज पर नई पत्ती की फोटो अपलोड कर सकते हैं या उपज "
                  "अनुमान पेज पर नया अनुमान लगा सकते हैं।",
        "empty": "आपके खाते में अभी कोई रोग स्कैन या उपज अनुमान नहीं है। रोग पहचान "
                 "पेज पर पत्ती की फोटो अपलोड करें, फिर मैं आपके पौधों के बारे में "
                 "बता सकता हूँ।",
        "note": "वैसे, {date} को आपके नवीनतम पत्ती स्कैन में {disease} "
                "({confidence}% विश्वास) पाया गया।",
        "note_yield": "वैसे, {date} को आपका नवीनतम उपज अनुमान प्रति पौधा प्रति सप्ताह "
                      "{week} किग्रा था।",
    },
}


class ChatInput(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    language: Optional[Literal["en", "kn", "hi"]] = None


Language = Literal["en", "kn", "hi"]


# Kannada and Devanagari Unicode blocks, used for script based language detection.
KANNADA_RANGE = (0x0C80, 0x0CFF)
DEVANAGARI_RANGE = (0x0900, 0x097F)


def _first_script_char(text: str) -> Optional[str]:
    for ch in text:
        if unicodedata.category(ch).startswith("L"):
            return ch
    return None


def detect_language(text: str, fallback: str = DEFAULT_LANGUAGE) -> str:
    """
    Detect the language a farmer is typing in by looking at the first letter.

    This matters more than the language stored in the user profile: a Kannada
    speaking farmer sitting in the app with English selected can still type a
    Kannada question, and they deserve an answer in Kannada.
    """
    ch = _first_script_char(text)
    if ch is None:
        return fallback

    code = ord(ch)
    if KANNADA_RANGE[0] <= code <= KANNADA_RANGE[1]:
        return "kn"
    if DEVANAGARI_RANGE[0] <= code <= DEVANAGARI_RANGE[1]:
        return "hi"
    return "en"


def normalize(text: str) -> str:
    return unicodedata.normalize("NFKC", text).strip().lower()


def contains_keyword(text: str, keyword: str) -> bool:
    """
    Keyword containment, script aware.

    For Latin keywords a strict word boundary is required. Plain substring
    matching is wrong there: "hi" is contained in "this" and "ph" is contained
    in "phone", which previously sent a question about how to use the app to the
    greeting handler and a question about a login to the soil pH handler.

    Kannada and Hindi are agglutinative, so an inflected word carries the stem as
    a prefix: ಕೀಟ ("insect") inside ಕೀಟಗಳು ("insects") and ನೀರು ("water") inside
    ನೀರಿನ ("of the water"). Requiring a full word boundary there would throw
    away most real farmer questions, so the keyword only has to start at a word
    boundary and may continue into the same word.
    """
    normalized_keyword = normalize(keyword)
    if normalized_keyword.isascii():
        pattern = r"(?<!\w)" + re.escape(normalized_keyword) + r"(?!\w)"
    else:
        pattern = r"(?<!\w)" + re.escape(normalized_keyword)
    return re.search(pattern, text) is not None


def build_index():
    """
    Fit the two TF-IDF indices over one document per intent.

    The two vectorisers are kept separate because their feature spaces have
    different shapes, so their cosine similarities are fused at query time
    instead of their matrices being added together.
    """
    documents = []
    for intent in INTENTS:
        paraphrases = []
        for language in LANGUAGES:
            paraphrases.extend(intent["questions"][language])
        documents.append(" \n".join(normalize(p) for p in paraphrases))

    word_vectoriser = TfidfVectorizer(
        analyzer="word",
        ngram_range=(1, 2),
        sublinear_tf=True,
        min_df=1,
    )
    char_vectoriser = TfidfVectorizer(
        analyzer="char_wb",
        ngram_range=(2, 4),
        sublinear_tf=True,
        min_df=1,
    )

    word_matrix = word_vectoriser.fit_transform(documents)
    char_matrix = char_vectoriser.fit_transform(documents)
    return word_matrix, char_matrix, word_vectoriser, char_vectoriser


# Word n-grams carry the semantic signal, character n-grams the spelling
# robustness for Indic scripts, so the two scores are fused with fixed weights.
WORD_WEIGHT = 0.65
CHAR_WEIGHT = 0.35

_word_matrix, _char_matrix, _word_vectoriser, _char_vectoriser = build_index()


def _similarities(query: str) -> list:
    normalized_query = normalize(query)
    query_word = _word_vectoriser.transform([normalized_query])
    query_char = _char_vectoriser.transform([normalized_query])

    word_scores = linear_kernel(query_word, _word_matrix).flatten()
    char_scores = linear_kernel(query_char, _char_matrix).flatten()

    return (WORD_WEIGHT * word_scores + CHAR_WEIGHT * char_scores).tolist()


def is_greeting(query: str, language: str) -> bool:
    normalized = normalize(query)
    keywords = list(GREETING_KEYWORDS["en"]) + list(GREETING_KEYWORDS[language])
    if any(contains_keyword(normalized, k) for k in keywords):
        return True
    scores = _similarities(query)
    return scores[0] >= GREETING_THRESHOLD


def rank_intents(query: str, language: str) -> list:
    """
    Rank every intent for a query.

    The TF-IDF cosine score alone is unreliable across three scripts: it is high
    for an English paraphrase but drops for Kannada and Hindi because those
    documents carry no spaces and are written with vowel marks, and it also
    creeps above the threshold for an unrelated question that happens to share
    common words. So the score is fused with curated multilingual keywords, and
    an intent is only accepted when either the TF-IDF score is clearly strong or
    at least one of its keywords is present.
    """
    tfidf_scores = _similarities(query)
    normalized = normalize(query)

    ranked = []
    for index, intent in enumerate(INTENTS):
        keywords = intent["keywords"][language]
        hits = sum(1 for k in keywords if contains_keyword(normalized, k))
        fused = tfidf_scores[index] + KEYWORD_WEIGHT * min(1.0, hits / 2)

        if tfidf_scores[index] >= STRONG_MATCH_THRESHOLD or hits >= 1:
            accepted = tfidf_scores[index] >= MATCH_THRESHOLD or hits >= 1
        else:
            accepted = False

        ranked.append({
            "index": index,
            "intent": intent,
            "tfidf": tfidf_scores[index],
            "keyword_hits": hits,
            "score": fused,
            "accepted": accepted,
        })

    ranked.sort(key=lambda r: r["score"], reverse=True)
    return ranked


def suggest_questions(matched_index: Optional[int], language: str, limit: int = MAX_SUGGESTIONS):
    """
    Offer the farmer a few example questions so an unfamiliar user always has
    something to click on. Taken from other intents so they broaden the topic.
    """
    suggestions = []
    for index, intent in enumerate(INTENTS):
        if len(suggestions) >= limit:
            break
        if matched_index is not None and index == matched_index:
            continue
        questions = intent["questions"][language]
        if questions:
            suggestions.append(questions[0])
    return suggestions


def answer_question(query: str, language: str) -> dict:
    if is_greeting(query, language):
        return {
            "reply": GREETING_ANSWERS[language],
            "intent": "greeting",
            "confidence": 1.0,
            "suggested_page": None,
            "suggested_questions": suggest_questions(None, language),
        }

    ranked = rank_intents(query, language)
    best = next((r for r in ranked if r["accepted"]), None)

    if best is None:
        return {
            "reply": FALLBACK_ANSWERS[language],
            "intent": "unknown",
            "confidence": round(ranked[0]["tfidf"], 4),
            "suggested_page": None,
            "suggested_questions": suggest_questions(None, language),
        }

    intent = best["intent"]
    return {
        "reply": intent["answers"][language],
        "intent": intent["id"],
        "confidence": round(min(1.0, best["score"]), 4),
        "suggested_page": intent.get("suggested_page"),
        "suggested_questions": suggest_questions(best["index"], language),
    }


def is_personal_query(query: str, language: str) -> bool:
    """True when the farmer is asking about their own scans/estimates."""
    normalized = normalize(query)
    cues = PERSONAL_CUES["en"] + PERSONAL_CUES[language]
    return any(contains_keyword(normalized, cue) for cue in cues)


def fetch_recent_records(db: Session, user: User, limit: int = RECORD_LIMIT):
    return (
        db.query(PredictionRecord)
        .filter(PredictionRecord.user_id == user.id)
        .order_by(PredictionRecord.id.desc())
        .limit(limit)
        .all()
    )


def _record_details(record: PredictionRecord) -> dict:
    if not record.details:
        return {}
    try:
        return json.loads(record.details)
    except (ValueError, TypeError):
        return {}


def _record_date(record: PredictionRecord) -> str:
    return record.created_at.strftime("%d %b %Y") if record.created_at else ""


def _describe_record(record: PredictionRecord, language: str, ui: dict) -> str:
    details = _record_details(record)
    if record.kind == "disease":
        disease = DISEASE_LABELS[language].get(
            details.get("disease"), details.get("disease", "")
        )
        confidence = round(float(details.get("confidence", 0)) * 100)
        return ui["disease"].format(
            date=_record_date(record), disease=disease, confidence=confidence
        )
    return ui["yield"].format(
        date=_record_date(record),
        week=details.get("predicted_yield_kg_per_plant_per_week", "?"),
        month=details.get("predicted_yield_kg_per_plant_per_month", "?"),
    )


def history_answer(records: list, language: str) -> dict:
    """Answer a 'my last scan / my history' question from stored predictions."""
    ui = HISTORY_UI[language]
    if not records:
        reply = ui["empty"]
    else:
        lines = [ui["header"]]
        lines.extend(_describe_record(r, language, ui) for r in records)
        lines.append(ui["footer"])
        reply = "\n".join(lines)

    return {
        "reply": reply,
        "intent": "history",
        "confidence": 1.0,
        "suggested_page": None,
        "suggested_questions": suggest_questions(None, language),
    }


def latest_activity_note(records: list, language: str) -> Optional[str]:
    """
    One-line personal context appended to a general answer so the assistant
    "draws on the farmer's own disease and yield history" (SRS 3.2.2 / 3.3.1)
    without replacing the general guidance.
    """
    if not records:
        return None
    ui = HISTORY_UI[language]
    record = records[0]
    details = _record_details(record)
    if record.kind == "disease":
        disease = DISEASE_LABELS[language].get(
            details.get("disease"), details.get("disease", "")
        )
        confidence = round(float(details.get("confidence", 0)) * 100)
        return ui["note"].format(
            date=_record_date(record), disease=disease, confidence=confidence
        )
    return ui["note_yield"].format(
        date=_record_date(record),
        week=details.get("predicted_yield_kg_per_plant_per_week", "?"),
    )


@router.post("/api/chat")
def chat(
    payload: ChatInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    language = detect_language(payload.message, payload.language or DEFAULT_LANGUAGE)
    records = fetch_recent_records(db, current_user)

    if is_personal_query(payload.message, language):
        result = history_answer(records, language)
    else:
        result = answer_question(payload.message, language)
        if result["intent"] not in ("greeting", "unknown"):
            note = latest_activity_note(records, language)
            if note:
                result["reply"] = f"{result['reply']}\n\n{note}"

    db.add(ChatMessage(user_id=current_user.id, role="user",
                       content=payload.message, language=language))
    db.add(ChatMessage(user_id=current_user.id, role="assistant",
                       content=result["reply"], language=language))
    db.commit()

    # NFR 3.5.2: never present a low-confidence answer as certain. `greeting`
    # and `history` are deterministic, so only real retrieved answers are judged.
    low_confidence = (
        result["intent"] not in ("greeting", "history")
        and result["confidence"] < LOW_CONFIDENCE_THRESHOLD
    )

    return {
        "reply": result["reply"],
        "detected_language": language,
        "language_name": LANGUAGE_NAMES[language],
        "intent": result["intent"],
        "confidence": result["confidence"],
        "low_confidence": low_confidence,
        "suggested_page": result["suggested_page"],
        "suggested_questions": result["suggested_questions"],
    }


@router.get("/api/chat/history")
def chat_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(ChatMessage)
        .filter(ChatMessage.user_id == current_user.id)
        .order_by(ChatMessage.id.desc())
        .limit(HISTORY_LIMIT)
        .all()
    )
    rows.reverse()

    return {
        "messages": [
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "language": m.language,
                "created_at": m.created_at.isoformat() if m.created_at else None,
            }
            for m in rows
        ]
    }


@router.delete("/api/chat/history")
def clear_chat_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    deleted = (
        db.query(ChatMessage)
        .filter(ChatMessage.user_id == current_user.id)
        .delete()
    )
    db.commit()
    return {"deleted": deleted}


@router.get("/api/chat/languages")
def supported_languages(current_user: User = Depends(get_current_user)):
    return {"languages": [{"code": code, "name": LANGUAGE_NAMES[code]} for code in LANGUAGES]}


@router.get("/api/chat/starter-questions")
def starter_questions(
    language: Language = DEFAULT_LANGUAGE,
    current_user: User = Depends(get_current_user),
):
    if language not in LANGUAGES:
        raise HTTPException(status_code=400, detail=f"Unsupported language: {language}")
    return {
        "language": language,
        "questions": [intent["questions"][language][0] for intent in INTENTS],
    }