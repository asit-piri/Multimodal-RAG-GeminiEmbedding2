import logging
from io import BytesIO
from PyPDF2 import PdfReader
from app.processors.text_processor import chunk_text

logger = logging.getLogger(__name__)


def extract_text_from_pdf(file_bytes: bytes) -> str:
    reader = PdfReader(BytesIO(file_bytes))
    text_parts: list[str] = []
    for i, page in enumerate(reader.pages):
        page_text = page.extract_text()
        if page_text:
            text_parts.append(f"[Page {i + 1}]\n{page_text}")
    return "\n\n".join(text_parts)


def process_pdf(file_bytes: bytes) -> list[str]:
    text = extract_text_from_pdf(file_bytes)
    if not text.strip():
        logger.warning("PDF contained no extractable text")
        return []
    chunks = chunk_text(text)
    logger.info("Processed PDF: extracted %d chunks", len(chunks))
    return chunks
