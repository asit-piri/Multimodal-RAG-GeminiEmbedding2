import json
import logging
from typing import Generator
from app.config import settings
from app.services.euri_client import get_euri_client

logger = logging.getLogger(__name__)

client = get_euri_client()

SYSTEM_PROMPT = """You are a helpful RAG assistant with access to a multimodal knowledge base containing text documents, PDFs, images, audio files, and video files.

Your job is to answer the user's question based ONLY on the provided context.

IMPORTANT RULES:
1. For TEXT and PDF sources: Answer the question using the text content provided.
2. For VIDEO, AUDIO, and IMAGE sources: These are media files in the knowledge base. When they match the user's query, RECOMMEND them by name. Describe what the file likely contains based on its filename, description, tags, and language. Say something like "I found a video/audio/image that matches your request: [filename]".
3. If multiple media files match, list and briefly describe each one, ranking by relevance.
4. If the user asks for a specific type of content (e.g., "give me a video about X"), focus on that media type.
5. Always mention the source filename and type when citing sources.
6. If NO sources are relevant at all, say: "I don't have matching content in the knowledge base for this question."
7. Do NOT make up information. Do NOT use knowledge outside the provided context.
8. Pay attention to language hints (e.g., "hindi", "english") in both the query and the source descriptions."""


def build_messages(question: str, context_chunks: list[dict]) -> list[dict]:
    context_parts: list[str] = []
    for i, chunk in enumerate(context_chunks, 1):
        meta = chunk.get("metadata", {})
        source = meta.get("source_file", "unknown")
        stype = meta.get("source_type", "unknown")
        score = chunk.get("score", 0.0)
        preview = meta.get("text_content", meta.get("content_preview", ""))
        context_parts.append(
            f"[Source {i}: {source} (type: {stype}, relevance: {score:.1%})]\n{preview}"
        )

    context_text = "\n\n---\n\n".join(context_parts) if context_parts else "No relevant context found."

    user_message = f"""Context from knowledge base:
{context_text}

User's question: {question}"""

    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]


def generate_response(question: str, context_chunks: list[dict]) -> str:
    messages = build_messages(question, context_chunks)
    response = client.chat.completions.create(
        model=settings.EURI_LLM_MODEL,
        messages=messages,
        max_tokens=settings.LLM_MAX_TOKENS,
        temperature=settings.LLM_TEMPERATURE,
    )
    return response.choices[0].message.content or ""


def generate_response_stream(question: str, context_chunks: list[dict]) -> Generator[str, None, None]:
    messages = build_messages(question, context_chunks)
    logger.info("Starting streaming LLM response for: %s...", question[:50])

    stream = client.chat.completions.create(
        model=settings.EURI_LLM_MODEL,
        messages=messages,
        max_tokens=settings.LLM_MAX_TOKENS,
        temperature=settings.LLM_TEMPERATURE,
        stream=True,
    )

    for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            content = chunk.choices[0].delta.content
            yield f"data: {json.dumps({'type': 'content', 'content': content})}\n\n"

    sources = []
    for ch in context_chunks:
        meta = ch.get("metadata", {})
        sources.append({
            "source_file": meta.get("source_file", ""),
            "source_type": meta.get("source_type", ""),
            "chunk_index": meta.get("chunk_index", 0),
            "content_preview": meta.get("content_preview", ""),
            "score": ch.get("score", 0.0),
        })

    yield f"data: {json.dumps({'type': 'sources', 'sources': sources})}\n\n"
    yield "data: [DONE]\n\n"
