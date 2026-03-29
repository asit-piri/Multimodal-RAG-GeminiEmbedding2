import logging
from tenacity import retry, stop_after_attempt, wait_exponential
from app.config import settings
from app.services.euri_client import get_euri_client

logger = logging.getLogger(__name__)

client = get_euri_client()


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def embed_text(text: str) -> list[float]:
    response = client.embeddings.create(
        model=settings.EURI_EMBEDDING_MODEL,
        input=text,
        dimensions=settings.EMBEDDING_DIMENSIONS,
    )
    return response.data[0].embedding


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def embed_texts(texts: list[str]) -> list[list[float]]:
    response = client.embeddings.create(
        model=settings.EURI_EMBEDDING_MODEL,
        input=texts,
        dimensions=settings.EMBEDDING_DIMENSIONS,
    )
    return [item.embedding for item in response.data]


def embed_query(query: str) -> list[float]:
    logger.info("Embedding query: %s...", query[:50])
    return embed_text(query)


def embed_document_chunks(chunks: list[str]) -> list[list[float]]:
    logger.info("Embedding %d document chunks", len(chunks))
    all_embeddings: list[list[float]] = []
    batch_size = 20
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i : i + batch_size]
        embeddings = embed_texts(batch)
        all_embeddings.extend(embeddings)
    return all_embeddings
