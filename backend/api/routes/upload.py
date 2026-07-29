"""POST /api/upload - Upload and ingest PDF documents."""
import logging
import os
import uuid
from fastapi import APIRouter, File, UploadFile, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from database.db import get_db
from services.document_service import ingest_document

router = APIRouter()
logger = logging.getLogger(__name__)

ALLOWED_TYPES = {"application/pdf"}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB


@router.post("/upload", status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    """Upload a PDF document, process it, and index it for semantic search."""
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File size exceeds 50 MB limit.")

    # Save to disk with unique name to avoid collisions
    unique_name = f"{uuid.uuid4().hex}_{file.filename}"
    filepath = os.path.join(settings.UPLOAD_DIR, unique_name)

    with open(filepath, "wb") as f:
        f.write(contents)

    logger.info(f"Saved upload: {unique_name} ({len(contents)} bytes)")

    try:
        doc = await ingest_document(db, filepath, file.filename, len(contents))
    except Exception as e:
        # Clean up file on failure
        if os.path.exists(filepath):
            os.remove(filepath)
        raise HTTPException(status_code=500, detail=f"Document processing failed: {str(e)}")

    return {
        "id": doc.id,
        "filename": doc.original_name,
        "page_count": doc.page_count,
        "chunk_count": doc.chunk_count,
        "status": doc.status,
        "message": "Document uploaded and indexed successfully.",
    }
