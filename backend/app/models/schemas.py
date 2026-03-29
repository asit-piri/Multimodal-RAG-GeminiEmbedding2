from pydantic import BaseModel, Field
from typing import Optional


class TextIngestRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Raw text to ingest")
    source_name: str = Field(default="manual_input", description="Name for the source")


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=1, description="User's question")
    source_type: Optional[str] = Field(default=None, description="Filter by source type")
    top_k: int = Field(default=5, ge=1, le=20, description="Number of results to retrieve")


class IngestResponse(BaseModel):
    status: str
    source_type: str
    source_file: str
    chunks_created: int
    message: str


class SourceReference(BaseModel):
    source_file: str
    source_type: str
    chunk_index: int
    content_preview: str
    score: float


class QueryResponse(BaseModel):
    answer: str
    sources: list[SourceReference]


class IngestedFileInfo(BaseModel):
    source_file: str
    source_type: str
    chunk_count: int
    timestamp: str


class HealthResponse(BaseModel):
    status: str
    services: dict[str, str]
