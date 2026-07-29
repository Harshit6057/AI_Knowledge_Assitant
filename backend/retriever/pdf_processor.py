"""
PDF processing: extract text, chunk, and prepare for embedding.
"""
import logging
from pathlib import Path
import fitz  # PyMuPDF

logger = logging.getLogger(__name__)


def extract_pages(filepath: str) -> list[dict]:
    """
    Extract text from each page of a PDF.
    Returns list of {"page": int, "text": str}
    """
    pages = []
    try:
        doc = fitz.open(filepath)
        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text("text").strip()
            if text:
                pages.append({"page": page_num + 1, "text": text})
        doc.close()
    except Exception as e:
        logger.error(f"Failed to extract PDF {filepath}: {e}")
        raise
    return pages


def chunk_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    """
    Split text into overlapping chunks by character count.
    """
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(text):
            break
        start = end - overlap
    return chunks


def process_pdf(filepath: str, doc_id: int, filename: str, chunk_size: int, overlap: int) -> list[dict]:
    """
    Full pipeline: extract → chunk → return metadata-enriched chunks.
    """
    pages = extract_pages(filepath)
    all_chunks = []

    for page_data in pages:
        page_chunks = chunk_text(page_data["text"], chunk_size, overlap)
        for i, chunk_text_val in enumerate(page_chunks):
            all_chunks.append({
                "text": chunk_text_val,
                "doc_id": doc_id,
                "filename": filename,
                "page": page_data["page"],
                "chunk_index": len(all_chunks),
            })

    logger.info(f"Processed '{filename}': {len(pages)} pages, {len(all_chunks)} chunks.")
    return all_chunks, len(pages)
