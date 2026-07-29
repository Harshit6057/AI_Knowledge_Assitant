"""
LangGraph state definition for the RAG pipeline.
"""
from typing import TypedDict, List, Optional


class RAGState(TypedDict):
    """Shared state passed between LangGraph nodes."""
    question: str
    session_id: str
    history: List[dict]

    # Retrieval
    retrieved_chunks: List[dict]
    confidence_score: float
    confidence_level: str

    # Context
    context: str

    # Generation
    draft_answer: str
    final_answer: str
    summary: str
    sources: List[dict]

    # Control
    validation_passed: bool
    error: Optional[str]
