import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    EURI_API_KEY: str = os.getenv("EURI_API_KEY", "")
    EURI_BASE_URL: str = os.getenv("EURI_BASE_URL", "https://api.euron.one/api/v1/euri")
    EURI_EMBEDDING_MODEL: str = os.getenv("EURI_EMBEDDING_MODEL", "gemini-embedding-2-preview")
    EURI_LLM_MODEL: str = os.getenv("EURI_LLM_MODEL", "gpt-4o-mini")

    PINECONE_API_KEY: str = os.getenv("PINECONE_API_KEY", "")
    PINECONE_INDEX_NAME: str = os.getenv("PINECONE_INDEX_NAME", "rag-multimodal")

    EMBEDDING_DIMENSIONS: int = 768
    PINECONE_METRIC: str = "cosine"
    PINECONE_CLOUD: str = "aws"
    PINECONE_REGION: str = "us-east-1"

    CHUNK_SIZE: int = 1024
    CHUNK_OVERLAP: int = 256
    MAX_TOKENS: int = 8192

    LLM_TEMPERATURE: float = 0.3
    LLM_MAX_TOKENS: int = 2048
    DEFAULT_TOP_K: int = 5

    MAX_PDF_PAGES: int = 6
    MAX_IMAGES_PER_REQUEST: int = 6
    MAX_VIDEO_SECONDS: int = 120

    ALLOWED_IMAGE_TYPES: list[str] = ["image/png", "image/jpeg"]
    ALLOWED_AUDIO_TYPES: list[str] = ["audio/mpeg", "audio/wav", "audio/mp3"]
    ALLOWED_VIDEO_TYPES: list[str] = ["video/mp4", "video/quicktime"]
    ALLOWED_PDF_TYPES: list[str] = ["application/pdf"]

    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:3001", "http://localhost:3002"]

    # Google Gemini API for media content analysis (video, audio, image description)
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")


settings = Settings()
