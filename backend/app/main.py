import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from app.config import settings
from app.routers import ingest, query
from app.services.vectorstore import ensure_index, list_ingested_files
from app.models.schemas import HealthResponse

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class CORSMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.method == "OPTIONS":
            response = Response(status_code=200)
        else:
            response = await call_next(request)

        origin = request.headers.get("origin", "")
        if origin:
            response.headers["Access-Control-Allow-Origin"] = origin
        else:
            response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS, PATCH"
        response.headers["Access-Control-Allow-Headers"] = "*"
        response.headers["Access-Control-Max-Age"] = "600"
        return response


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up — ensuring Pinecone index exists...")
    try:
        ensure_index()
        logger.info("Pinecone index ready")
    except Exception as e:
        logger.error("Failed to initialize Pinecone: %s", e)
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="Multimodal RAG System",
    description="RAG system with Gemini Embedding 2 Preview, Pinecone, and OpenAI via Euri API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(CORSMiddleware)

app.include_router(ingest.router)
app.include_router(query.router)


@app.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    return HealthResponse(
        status="healthy",
        services={
            "embedding": f"{settings.EURI_EMBEDDING_MODEL} via Euri",
            "llm": f"{settings.EURI_LLM_MODEL} via Euri",
            "vectordb": f"Pinecone ({settings.PINECONE_INDEX_NAME})",
        },
    )


@app.get("/ingested")
async def get_ingested_files():
    try:
        return list_ingested_files()
    except Exception as e:
        logger.error("Failed to list ingested files: %s", e)
        return []
