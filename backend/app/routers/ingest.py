import logging
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.models.schemas import TextIngestRequest, IngestResponse
from app.processors.text_processor import chunk_text
from app.processors.pdf_processor import process_pdf
from app.processors.image_processor import validate_image, process_image
from app.processors.audio_processor import validate_audio, process_audio
from app.processors.video_processor import validate_video, process_video
from app.services.rag_pipeline import ingest_text_chunks

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/ingest", tags=["ingestion"])


@router.post("/text", response_model=IngestResponse)
async def ingest_text(request: TextIngestRequest) -> IngestResponse:
    try:
        chunks = chunk_text(request.text)
        count = ingest_text_chunks(chunks, "text", request.source_name)
        return IngestResponse(
            status="success",
            source_type="text",
            source_file=request.source_name,
            chunks_created=count,
            message=f"Successfully ingested {count} text chunks",
        )
    except Exception as e:
        logger.error("Text ingestion failed: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/pdf", response_model=IngestResponse)
async def ingest_pdf(file: UploadFile = File(...)) -> IngestResponse:
    if file.content_type not in ["application/pdf"]:
        raise HTTPException(status_code=400, detail="Only PDF files are accepted")

    try:
        file_bytes = await file.read()
        chunks = process_pdf(file_bytes)
        if not chunks:
            raise HTTPException(status_code=400, detail="No text could be extracted from PDF")

        count = ingest_text_chunks(chunks, "pdf", file.filename or "uploaded.pdf")
        return IngestResponse(
            status="success",
            source_type="pdf",
            source_file=file.filename or "uploaded.pdf",
            chunks_created=count,
            message=f"Successfully ingested {count} chunks from PDF",
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error("PDF ingestion failed: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/image", response_model=IngestResponse)
async def ingest_image(
    file: UploadFile = File(...),
    description: str = Form(default=""),
    tags: str = Form(default=""),
) -> IngestResponse:
    if not validate_image(file.filename or "", file.content_type or ""):
        raise HTTPException(status_code=400, detail="Only PNG and JPEG images are accepted")

    try:
        file_bytes = await file.read()
        filename = file.filename or "uploaded_image"
        chunks = process_image(file_bytes, filename, description, tags)
        count = ingest_text_chunks(chunks, "image", filename)
        return IngestResponse(
            status="success",
            source_type="image",
            source_file=filename,
            chunks_created=count,
            message=f"Successfully ingested image with {count} content chunks",
        )
    except Exception as e:
        logger.error("Image ingestion failed: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/audio", response_model=IngestResponse)
async def ingest_audio(
    file: UploadFile = File(...),
    description: str = Form(default=""),
    tags: str = Form(default=""),
) -> IngestResponse:
    if not validate_audio(file.content_type or ""):
        raise HTTPException(status_code=400, detail="Only MP3 and WAV audio files are accepted")

    try:
        file_bytes = await file.read()
        filename = file.filename or "uploaded_audio"
        chunks = process_audio(file_bytes, filename, description, tags)
        count = ingest_text_chunks(chunks, "audio", filename)
        return IngestResponse(
            status="success",
            source_type="audio",
            source_file=filename,
            chunks_created=count,
            message=f"Successfully ingested audio with {count} content chunks",
        )
    except Exception as e:
        logger.error("Audio ingestion failed: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/video", response_model=IngestResponse)
async def ingest_video(
    file: UploadFile = File(...),
    description: str = Form(default=""),
    tags: str = Form(default=""),
) -> IngestResponse:
    if not validate_video(file.content_type or ""):
        raise HTTPException(status_code=400, detail="Only MP4 and MOV video files are accepted")

    try:
        file_bytes = await file.read()
        filename = file.filename or "uploaded_video"
        chunks = process_video(file_bytes, filename, description, tags)
        count = ingest_text_chunks(chunks, "video", filename)
        return IngestResponse(
            status="success",
            source_type="video",
            source_file=filename,
            chunks_created=count,
            message=f"Successfully ingested video with {count} content chunks",
        )
    except Exception as e:
        logger.error("Video ingestion failed: %s", e)
        raise HTTPException(status_code=500, detail=str(e))
