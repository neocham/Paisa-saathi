"""All Sarvam API calls live here."""
import json
import os
import time

from sarvamai import SarvamAI

LANGUAGES = {"hi-IN": "Hindi", "en-IN": "English", "bn-IN": "Bengali",
             "ta-IN": "Tamil", "te-IN": "Telugu", "mr-IN": "Marathi"}


def client():
    return SarvamAI(api_subscription_key=os.environ["SARVAM_API_KEY"])


def speech_to_text(audio: bytes, mime: str) -> str:
    """Short clips only (keep under 30 seconds)."""
    ext = "mp4" if "mp4" in mime else "webm"
    result = client().speech_to_text.transcribe(
        file=(f"clip.{ext}", audio, f"audio/{ext}"),
        model="saaras:v3", mode="transcribe", language_code="unknown")
    return result.transcript


def chat_json(system: str, user: str) -> dict:
    """Ask Sarvam-105B for a JSON object and parse it."""
    reply = client().chat.completions(
        model="sarvam-105b",
        messages=[{"role": "system", "content": system + " Reply with one JSON object only."},
                  {"role": "user", "content": user}],
        response_format={"type": "json_object"},
        reasoning_effort="low", temperature=0.2, max_tokens=4000)
    text = reply.choices[0].message.content or ""
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise ValueError("The model did not return JSON. Please try again.")
    return json.loads(text[start:end + 1])


def text_to_speech(text: str, lang: str) -> str:
    """Returns base64 WAV audio."""
    result = client().text_to_speech.convert(
        text=text[:2400], language_code=lang, model="bulbul:v3", speaker="priya")
    return result.audios[0]


def read_document(filename: str, data: bytes) -> str:
    """OCR a bill (PDF, JPG or PNG) with Sarvam Vision."""
    c = client()
    job = c.doc_ai.parse(file=[(filename, data)], output_format="md")
    deadline = time.time() + 120
    while True:
        status = c.doc_ai.get_status(job.job_id).status
        if status in ("completed", "partially_completed"):
            break
        if status in ("failed", "rejected"):
            raise ValueError("Could not read this file. Try a clearer photo.")
        if time.time() > deadline:
            raise ValueError("Reading the bill took too long. Try again.")
        time.sleep(3)
    result = c.doc_ai.get_results(job.job_id)
    lines = [block.text
             for doc in result.documents
             for page in (doc.pages or [])
             for block in (page.blocks or []) if block.text]
    if not lines:
        raise ValueError("No text found. Try a clearer photo.")
    return "\n".join(lines)[:8000]
