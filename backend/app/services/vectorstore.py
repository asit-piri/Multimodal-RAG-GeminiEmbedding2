import logging
from datetime import datetime, timezone
from pinecone import Pinecone, ServerlessSpec
from app.config import settings

logger = logging.getLogger(__name__)

pc = Pinecone(api_key=settings.PINECONE_API_KEY)

NAMESPACE_MAP = {
    "text": "ns_text",
    "pdf": "ns_pdf",
    "image": "ns_image",
    "audio": "ns_audio",
    "video": "ns_video",
}


def ensure_index() -> None:
    existing = [idx.name for idx in pc.list_indexes()]
    if settings.PINECONE_INDEX_NAME not in existing:
        logger.info("Creating Pinecone index: %s", settings.PINECONE_INDEX_NAME)
        pc.create_index(
            name=settings.PINECONE_INDEX_NAME,
            dimension=settings.EMBEDDING_DIMENSIONS,
            metric=settings.PINECONE_METRIC,
            spec=ServerlessSpec(
                cloud=settings.PINECONE_CLOUD,
                region=settings.PINECONE_REGION,
            ),
        )
    else:
        logger.info("Pinecone index '%s' already exists", settings.PINECONE_INDEX_NAME)


def get_index():
    return pc.Index(settings.PINECONE_INDEX_NAME)


def upsert_vectors(
    embeddings: list[list[float]],
    chunks: list[str],
    source_type: str,
    source_file: str,
) -> int:
    index = get_index()
    namespace = NAMESPACE_MAP.get(source_type, "ns_text")
    timestamp = datetime.now(timezone.utc).isoformat()

    vectors = []
    for i, (embedding, chunk) in enumerate(zip(embeddings, chunks)):
        vector_id = f"{source_file}_{source_type}_{i}_{int(datetime.now(timezone.utc).timestamp())}"
        metadata = {
            "source_type": source_type,
            "source_file": source_file,
            "chunk_index": i,
            "content_preview": chunk[:200] if isinstance(chunk, str) else "",
            "text_content": chunk if isinstance(chunk, str) else "",
            "timestamp": timestamp,
        }
        vectors.append({"id": vector_id, "values": embedding, "metadata": metadata})

    batch_size = 100
    for i in range(0, len(vectors), batch_size):
        batch = vectors[i : i + batch_size]
        index.upsert(vectors=batch, namespace=namespace)
        logger.info("Upserted batch %d-%d to namespace %s", i, i + len(batch), namespace)

    return len(vectors)


def query_vectors(
    query_embedding: list[float],
    top_k: int = 5,
    source_type: str | None = None,
) -> list[dict]:
    index = get_index()

    if source_type and source_type in NAMESPACE_MAP:
        namespaces = [NAMESPACE_MAP[source_type]]
    else:
        namespaces = list(NAMESPACE_MAP.values())

    all_results: list[dict] = []

    for ns in namespaces:
        try:
            results = index.query(
                vector=query_embedding,
                top_k=top_k,
                namespace=ns,
                include_metadata=True,
            )
            for match in results.matches:
                all_results.append({
                    "id": match.id,
                    "score": match.score,
                    "metadata": match.metadata,
                })
        except Exception as e:
            logger.warning("Query failed for namespace %s: %s", ns, e)

    all_results.sort(key=lambda x: x["score"], reverse=True)
    return all_results[:top_k]


def list_ingested_files() -> list[dict]:
    index = get_index()
    stats = index.describe_index_stats()
    files: list[dict] = []

    for ns_name, ns_stats in (stats.namespaces or {}).items():
        source_type = next(
            (k for k, v in NAMESPACE_MAP.items() if v == ns_name), "unknown"
        )
        files.append({
            "namespace": ns_name,
            "source_type": source_type,
            "vector_count": ns_stats.vector_count,
        })

    return files
