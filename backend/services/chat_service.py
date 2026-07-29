"""
Chat service: orchestrates the LangGraph RAG pipeline and persists history.
"""
import json
import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database.models import ChatHistory
from graph.workflow import rag_graph

logger = logging.getLogger(__name__)


async def get_session_history(db: AsyncSession, session_id: str, limit: int = 6) -> list[dict]:
    """Retrieve recent conversation history for memory."""
    result = await db.execute(
        select(ChatHistory)
        .where(ChatHistory.session_id == session_id)
        .order_by(ChatHistory.created_at.desc())
        .limit(limit)
    )
    rows = result.scalars().all()
    # Return in chronological order
    return [{"user": r.user_message, "assistant": r.assistant_message} for r in reversed(rows)]


async def process_chat(db: AsyncSession, question: str, session_id: str) -> dict:
    """
    Run the LangGraph RAG pipeline and persist the result.
    Returns structured response with answer, summary, sources, confidence.
    """
    history = await get_session_history(db, session_id)

    # Execute LangGraph pipeline
    initial_state = {
        "question": question,
        "session_id": session_id,
        "history": history,
        "retrieved_chunks": [],
        "confidence_score": 0.0,
        "confidence_level": "low",
        "context": "",
        "draft_answer": "",
        "final_answer": "",
        "summary": "",
        "sources": [],
        "validation_passed": False,
        "error": None,
    }

    final_state = await rag_graph.ainvoke(initial_state)

    # Persist to DB
    record = ChatHistory(
        session_id=session_id,
        user_message=question,
        assistant_message=final_state["final_answer"],
        sources=json.dumps(final_state.get("sources", [])),
        confidence=final_state.get("confidence_level", "low"),
        confidence_score=final_state.get("confidence_score", 0.0),
    )
    db.add(record)
    await db.commit()

    return {
        "answer": final_state["final_answer"],
        "summary": final_state.get("summary", ""),
        "sources": final_state.get("sources", []),
        "confidence": final_state.get("confidence_level", "low"),
        "confidence_score": round(final_state.get("confidence_score", 0.0), 4),
        "session_id": session_id,
    }


async def get_history(db: AsyncSession, session_id: str) -> list[dict]:
    """Get full chat history for a session."""
    result = await db.execute(
        select(ChatHistory)
        .where(ChatHistory.session_id == session_id)
        .order_by(ChatHistory.created_at.asc())
    )
    rows = result.scalars().all()
    return [
        {
            "id": r.id,
            "user_message": r.user_message,
            "assistant_message": r.assistant_message,
            "sources": json.loads(r.sources),
            "confidence": r.confidence,
            "confidence_score": r.confidence_score,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]


async def get_all_sessions(db: AsyncSession) -> list[dict]:
    """Get all unique sessions with message counts."""
    result = await db.execute(
        select(ChatHistory).order_by(ChatHistory.created_at.desc())
    )
    rows = result.scalars().all()

    sessions: dict[str, dict] = {}
    for r in rows:
        if r.session_id not in sessions:
            sessions[r.session_id] = {
                "session_id": r.session_id,
                "message_count": 0,
                "last_message": r.user_message[:60],
                "created_at": r.created_at.isoformat(),
            }
        sessions[r.session_id]["message_count"] += 1

    return list(sessions.values())
