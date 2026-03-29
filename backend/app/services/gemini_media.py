"""
Uses Google Gemini API to analyze media files (video, audio, image)
and generate rich text descriptions for embedding and search.
"""
import base64
import io
import logging
import mimetypes
import time
from tenacity import retry, stop_after_attempt, wait_exponential
from google import genai
from google.genai import types
from app.config import settings

logger = logging.getLogger(__name__)

client = genai.Client(api_key=settings.GEMINI_API_KEY)

VIDEO_PROMPT = """Analyze this video thoroughly and provide a detailed description including:
1. Main topic/subject of the video
2. Key points discussed or shown
3. Language spoken (if any speech)
4. Visual content description
5. Any text visible on screen
6. Target audience
7. Summary in 2-3 sentences

Be as detailed as possible to help with search and retrieval."""

AUDIO_PROMPT = """Analyze this audio thoroughly and provide a detailed description including:
1. Main topic/subject discussed
2. Key points and important information mentioned
3. Language spoken
4. Speaker details (number of speakers, tone, etc.)
5. Any notable quotes or statements
6. Summary in 2-3 sentences

If there is speech, transcribe the key parts. Be as detailed as possible."""

IMAGE_PROMPT = """Analyze this image thoroughly and provide a detailed description including:
1. Main subject/content of the image
2. Text visible in the image (OCR)
3. Colors, layout, and visual elements
4. Context and purpose of the image
5. Any diagrams, charts, or data shown
6. Summary in 1-2 sentences

Be as detailed as possible to help with search and retrieval."""


def _wait_for_file(uploaded_file) -> None:
    """Wait until a Gemini uploaded file finishes processing."""
    while uploaded_file.state and uploaded_file.state.name == "PROCESSING":
        time.sleep(2)
        file_name = uploaded_file.name or ""
        uploaded_file = client.files.get(name=file_name)
    if uploaded_file.state and uploaded_file.state.name == "FAILED":
        raise ValueError(f"File processing failed: {uploaded_file.state.name}")


def _cleanup_file(uploaded_file) -> None:
    """Delete uploaded file from Gemini storage."""
    try:
        if uploaded_file.name:
            client.files.delete(name=uploaded_file.name)
    except Exception:
        pass


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def analyze_video(file_bytes: bytes, filename: str, mime_type: str = "video/mp4") -> str:
    """Upload video to Gemini and get a detailed description."""
    logger.info("Analyzing video with Gemini: %s (%d bytes)", filename, len(file_bytes))

    uploaded_file = client.files.upload(
        file=io.BytesIO(file_bytes),
        config={"mime_type": mime_type, "display_name": filename},
    )
    _wait_for_file(uploaded_file)

    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=[uploaded_file, VIDEO_PROMPT],
    )

    description = response.text or ""
    logger.info("Video analysis complete for %s: %d chars", filename, len(description))
    _cleanup_file(uploaded_file)
    return description


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def analyze_audio(file_bytes: bytes, filename: str, mime_type: str = "audio/mpeg") -> str:
    """Upload audio to Gemini and get a detailed description/transcription."""
    logger.info("Analyzing audio with Gemini: %s (%d bytes)", filename, len(file_bytes))

    uploaded_file = client.files.upload(
        file=io.BytesIO(file_bytes),
        config={"mime_type": mime_type, "display_name": filename},
    )
    _wait_for_file(uploaded_file)

    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=[uploaded_file, AUDIO_PROMPT],
    )

    description = response.text or ""
    logger.info("Audio analysis complete for %s: %d chars", filename, len(description))
    _cleanup_file(uploaded_file)
    return description


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def analyze_image(file_bytes: bytes, filename: str, mime_type: str = "image/jpeg") -> str:
    """Send image to Gemini and get a detailed description."""
    logger.info("Analyzing image with Gemini: %s (%d bytes)", filename, len(file_bytes))

    b64_data = base64.standard_b64encode(file_bytes).decode("utf-8")

    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=[
            types.Content(
                parts=[
                    types.Part.from_bytes(data=file_bytes, mime_type=mime_type),
                    types.Part.from_text(text=IMAGE_PROMPT),
                ]
            )
        ],
    )

    description = response.text or ""
    logger.info("Image analysis complete for %s: %d chars", filename, len(description))
    return description


def get_mime_type(filename: str, default: str) -> str:
    """Detect MIME type from filename."""
    mime, _ = mimetypes.guess_type(filename)
    return mime or default


def safe_analyze_video(file_bytes: bytes, filename: str, mime_type: str = "video/mp4") -> str:
    """Analyze video with Gemini, fall back to filename-based description on failure."""
    try:
        return analyze_video(file_bytes, filename, mime_type)
    except Exception as e:
        logger.warning("Gemini video analysis failed for %s: %s. Using filename-based description.", filename, e)
        return ""


def safe_analyze_audio(file_bytes: bytes, filename: str, mime_type: str = "audio/mpeg") -> str:
    """Analyze audio with Gemini, fall back to filename-based description on failure."""
    try:
        return analyze_audio(file_bytes, filename, mime_type)
    except Exception as e:
        logger.warning("Gemini audio analysis failed for %s: %s. Using filename-based description.", filename, e)
        return ""


def safe_analyze_image(file_bytes: bytes, filename: str, mime_type: str = "image/jpeg") -> str:
    """Analyze image with Gemini, fall back to filename-based description on failure."""
    try:
        return analyze_image(file_bytes, filename, mime_type)
    except Exception as e:
        logger.warning("Gemini image analysis failed for %s: %s. Using filename-based description.", filename, e)
        return ""
