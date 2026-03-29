import logging
from typing import Generator
from app.services.embedding import embed_query, embed_document_chunks
from app.services.vectorstore import upsert_vectors, query_vectors
from app.services.llm import generate_response, generate_response_stream

logger = logging.getLogger(__name__)


def ingest_text_chunks(
    chunks: list[str],
    source_type: str,
    source_file: str,
) -> int:
    embeddings = embed_document_chunks(chunks)
    count = upsert_vectors(embeddings, chunks, source_type, source_file)
    logger.info("Ingested %d chunks from %s (%s)", count, source_file, source_type)
    return count


def query_rag(
    question: str,
    source_type: str | None = None,
    top_k: int = 5,
) -> dict:
    query_emb = embed_query(question)
    results = query_vectors(query_emb, top_k=top_k, source_type=source_type)
    answer = generate_response(question, results)

    sources = []
    for r in results:
        meta = r.get("metadata", {})
        sources.append({
            "source_file": meta.get("source_file", ""),
            "source_type": meta.get("source_type", ""),
            "chunk_index": meta.get("chunk_index", 0),
            "content_preview": meta.get("content_preview", ""),
            "score": r.get("score", 0.0),
        })

    return {"answer": answer, "sources": sources}


def query_rag_stream(
    question: str,
    source_type: str | None = None,
    top_k: int = 5,
) -> Generator[str, None, None]:
    query_emb = embed_query(question)
    results = query_vectors(query_emb, top_k=top_k, source_type=source_type)
    yield from generate_response_stream(question, results)
