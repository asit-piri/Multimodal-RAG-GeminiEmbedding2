import logging
from app.config import settings
from app.processors.media_utils import build_rich_description
from app.services.gemini_media import safe_analyze_image, get_mime_type

logger = logging.getLogger(__name__)


def validate_image(filename: str, content_type: str) -> bool:
    if content_type not in settings.ALLOWED_IMAGE_TYPES:
        logger.warning("Rejected image with content type: %s", content_type)
        return False
    return True


def process_image(
    file_bytes: bytes,
    filename: str,
    description: str = "",
    tags: str = "",
) -> list[str]:
    """Analyze image content with Gemini and build rich searchable description."""
    mime = get_mime_type(filename, "image/jpeg")
    ai_description = safe_analyze_image(file_bytes, filename, mime)

    filename_desc = build_rich_description(filename, "image", description, tags)
    full_content = f"{filename_desc}\n\nContent Analysis:\n{ai_description}"

    logger.info("Processed image with Gemini: %s -> %d chars", filename, len(full_content))

    from app.processors.text_processor import chunk_text
    if len(full_content) > settings.CHUNK_SIZE:
        chunks = chunk_text(full_content)
        prefix = f"[Image: {filename}] "
        return [prefix + chunk for chunk in chunks]

    return [full_content]
