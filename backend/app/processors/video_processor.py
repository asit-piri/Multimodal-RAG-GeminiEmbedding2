import logging
from app.config import settings
from app.processors.media_utils import build_rich_description
from app.services.gemini_media import safe_analyze_video, get_mime_type

logger = logging.getLogger(__name__)


def validate_video(content_type: str) -> bool:
    if content_type not in settings.ALLOWED_VIDEO_TYPES:
        logger.warning("Rejected video with content type: %s", content_type)
        return False
    return True


def process_video(
    file_bytes: bytes,
    filename: str,
    description: str = "",
    tags: str = "",
) -> list[str]:
    """Analyze video content with Gemini and build rich searchable chunks."""
    # Get AI-generated description of the video content
    mime = get_mime_type(filename, "video/mp4")
    ai_description = safe_analyze_video(file_bytes, filename, mime)

    # Combine AI analysis with filename metadata
    filename_desc = build_rich_description(filename, "video", description, tags)
    full_content = f"{filename_desc}\n\nContent Analysis:\n{ai_description}"

    logger.info("Processed video with Gemini: %s -> %d chars", filename, len(full_content))

    # Split into chunks if the description is very long
    from app.processors.text_processor import chunk_text
    if len(full_content) > settings.CHUNK_SIZE:
        chunks = chunk_text(full_content)
        # Prepend filename context to each chunk
        prefix = f"[Video: {filename}] "
        return [prefix + chunk for chunk in chunks]

    return [full_content]
