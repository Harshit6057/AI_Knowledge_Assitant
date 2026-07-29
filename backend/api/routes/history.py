"""Chat history routes."""
import logging
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from database.db import get_db
from services.chat_service import get_history, get_all_sessions

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/history")
async def chat_history(
    session_id: str = Query(..., description="Session ID to retrieve history for"),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve full chat history for a session."""
    return await get_history(db, session_id)


@router.get("/sessions")
async def list_sessions(db: AsyncSession = Depends(get_db)):
    """List all conversation sessions."""
    return await get_all_sessions(db)
