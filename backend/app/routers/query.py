import logging
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from app.models.schemas import QueryRequest, QueryResponse, SourceReference
from app.services.rag_pipeline import query_rag, query_rag_stream

logger = logging.getLogger(__name__)
router = APIRouter(tags=["query"])


@router.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest) -> QueryResponse:
    try:
        result = query_rag(
            question=request.question,
            source_type=request.source_type,
            top_k=request.top_k,
        )
        sources = [SourceReference(**s) for s in result["sources"]]
        return QueryResponse(answer=result["answer"], sources=sources)
    except Exception as e:
        logger.error("Query failed: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/query/stream")
async def query_stream(request: QueryRequest) -> StreamingResponse:
    try:
        stream = query_rag_stream(
            question=request.question,
            source_type=request.source_type,
            top_k=request.top_k,
        )
        return StreamingResponse(stream, media_type="text/event-stream")
    except Exception as e:
        logger.error("Stream query failed: %s", e)
        raise HTTPException(status_code=500, detail=str(e))
