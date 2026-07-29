"""Document management routes: list, delete, reindex."""
import logging
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from database.db import get_db
from services.document_service import get_all_documents, delete_document, get_document_by_id

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/documents")
async def list_documents(db: AsyncSession = Depends(get_db)):
    """Return all indexed documents with metadata."""
    docs = await get_all_documents(db)
    return [
        {
            "id": d.id,
            "filename": d.original_name,
            "file_size": d.file_size,
            "page_count": d.page_count,
            "chunk_count": d.chunk_count,
            "status": d.status,
            "created_at": d.created_at.isoformat(),
        }
        for d in docs
    ]


@router.delete("/document/{doc_id}", status_code=200)
async def remove_document(doc_id: int, db: AsyncSession = Depends(get_db)):
    """Delete a document and its embeddings."""
    success = await delete_document(db, doc_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Document {doc_id} not found.")
    return {"message": f"Document {doc_id} deleted successfully."}


@router.get("/document/{doc_id}")
async def get_document(doc_id: int, db: AsyncSession = Depends(get_db)):
    """Get a single document's metadata."""
    doc = await get_document_by_id(db, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail=f"Document {doc_id} not found.")
    return {
        "id": doc.id,
        "filename": doc.original_name,
        "file_size": doc.file_size,
        "page_count": doc.page_count,
        "chunk_count": doc.chunk_count,
        "status": doc.status,
        "created_at": doc.created_at.isoformat(),
    }
