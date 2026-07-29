"""GET /health - Health check endpoint."""
from fastapi import APIRouter
from vectorstore.faiss_store import vector_store

router = APIRouter()


@router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "Enterprise AI Knowledge Hub",
        "version": "1.0.0",
        "vectors_indexed": vector_store.total_vectors,
    }
