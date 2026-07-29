"""
Document service: handles PDF ingestion, embedding, and database persistence.
"""
import logging
import os
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete

from config import settings
from database.models import Document
from retriever.pdf_processor import process_pdf
from vectorstore.faiss_store import vector_store

logger = logging.getLogger(__name__)


async def ingest_document(db: AsyncSession, filepath: str, original_name: str, file_size: int) -> Document:
    """
    Full ingestion pipeline:
    1. Save document record (status=processing)
    2. Extract & chunk PDF
    3. Embed and store in FAISS
    4. Update record to ready
    """
    filename = os.path.basename(filepath)

    # Create DB record
    doc = Document(
        filename=filename,
        original_name=original_name,
        file_size=file_size,
        status="processing",
    )
    db.add(doc)
    await db.commit()
    await db.refresh(doc)

    try:
        chunks, page_count = process_pdf(
            filepath, doc.id, original_name,
            settings.CHUNK_SIZE, settings.CHUNK_OVERLAP
        )

        # Store in FAISS
        vector_store.add_chunks(chunks)

        # Update record
        doc.page_count = page_count
        doc.chunk_count = len(chunks)
        doc.status = "ready"
        await db.commit()
        await db.refresh(doc)

        logger.info(f"Document ingested: {original_name} (id={doc.id})")
    except Exception as e:
        doc.status = "error"
        await db.commit()
        logger.error(f"Ingestion failed for {original_name}: {e}")
        raise

    return doc


async def get_all_documents(db: AsyncSession) -> list[Document]:
    result = await db.execute(select(Document).order_by(Document.created_at.desc()))
    return result.scalars().all()


async def get_document_by_id(db: AsyncSession, doc_id: int) -> Document | None:
    result = await db.execute(select(Document).where(Document.id == doc_id))
    return result.scalar_one_or_none()


async def delete_document(db: AsyncSession, doc_id: int) -> bool:
    """Delete document from DB, FAISS, and filesystem."""
    doc = await get_document_by_id(db, doc_id)
    if not doc:
        return False

    # Remove from vector store
    vector_store.delete_by_doc_id(doc_id)

    # Remove file from disk
    filepath = os.path.join(settings.UPLOAD_DIR, doc.filename)
    if os.path.exists(filepath):
        os.remove(filepath)

    # Remove from DB
    await db.execute(delete(Document).where(Document.id == doc_id))
    await db.commit()

    logger.info(f"Document deleted: id={doc_id}")
    return True
