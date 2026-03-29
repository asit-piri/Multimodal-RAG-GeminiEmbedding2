import logging
from app.config import settings

logger = logging.getLogger(__name__)

SEPARATORS = ["\n\n", "\n", ". ", " ", ""]


def _split_by_separator(text: str, separator: str) -> list[str]:
    if separator == "":
        return list(text)
    return text.split(separator)


def chunk_text(text: str) -> list[str]:
    chunk_size = settings.CHUNK_SIZE
    chunk_overlap = settings.CHUNK_OVERLAP

    chunks: list[str] = []
    _recursive_split(text, SEPARATORS, chunk_size, chunk_overlap, chunks)
    logger.info("Split text into %d chunks", len(chunks))
    return chunks


def _recursive_split(
    text: str,
    separators: list[str],
    chunk_size: int,
    chunk_overlap: int,
    result: list[str],
) -> None:
    if len(text) <= chunk_size:
        stripped = text.strip()
        if stripped:
            result.append(stripped)
        return

    separator = separators[0] if separators else ""
    remaining_seps = separators[1:] if len(separators) > 1 else [""]

    parts = _split_by_separator(text, separator)

    current_chunk = ""
    for part in parts:
        candidate = (current_chunk + separator + part) if current_chunk else part

        if len(candidate) <= chunk_size:
            current_chunk = candidate
        else:
            if current_chunk:
                stripped = current_chunk.strip()
                if stripped:
                    result.append(stripped)

                # Overlap: keep the tail of the current chunk
                if chunk_overlap > 0 and len(current_chunk) > chunk_overlap:
                    current_chunk = current_chunk[-chunk_overlap:] + separator + part
                else:
                    current_chunk = part
            else:
                # Single part exceeds chunk_size — split deeper
                if remaining_seps:
                    _recursive_split(part, remaining_seps, chunk_size, chunk_overlap, result)
                    current_chunk = ""
                else:
                    # Last resort: hard split
                    for i in range(0, len(part), chunk_size - chunk_overlap):
                        slice_text = part[i : i + chunk_size].strip()
                        if slice_text:
                            result.append(slice_text)
                    current_chunk = ""

    if current_chunk.strip():
        result.append(current_chunk.strip())
