"""Redis cache and session API router endpoints."""

import logging
from typing import Dict, Any, Optional

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel

from ..services.cache import CacheService
from ..services.session import SessionService
from core.dependencies import get_database_status


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/redis", tags=["Redis"])


class CacheSetRequest(BaseModel):
    """Request model for setting cache values."""

    key: str
    value: str
    ttl: Optional[int] = 300


# Cache endpoints
@router.post("/cache/")
async def set_cache(request: CacheSetRequest):
    """Set a cache value."""
    try:
        await CacheService.set(request.key, request.value, request.ttl)
        return {"status": "success", "key": request.key, "ttl": request.ttl}
    except Exception as e:
        logger.error(f"Error setting cache: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@router.get("/cache/{key}")
async def get_cache(key: str):
    """Get a cache value."""
    try:
        value = await CacheService.get(key)
        if value is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Key not found"
            )
        return {"key": key, "value": value}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting cache: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@router.delete("/cache/{key}")
async def delete_cache(key: str):
    """Delete a cache value."""
    try:
        deleted = await CacheService.delete(key)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Key not found"
            )
        return {"status": "success", "key": key}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting cache: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


# Session endpoints
@router.post("/sessions/")
async def create_session(
    user_id: str = Query(...), username: str = Query(...), ttl: int = Query(3600)
) -> Dict[str, Any]:
    """Create a new session."""
    try:
        session_data = {"user_id": user_id, "username": username}
        session_id = await SessionService.create_session(session_data, ttl)
        return {"session_id": session_id, "ttl": ttl, "data": session_data}
    except Exception as e:
        logger.error(f"Error creating session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@router.get("/sessions/{session_id}")
async def get_session(session_id: str) -> Dict[str, Any]:
    """Get session data."""
    try:
        session_data = await SessionService.get_session(session_id)
        if session_data is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Session not found"
            )
        return {"session_id": session_id, "data": session_data}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@router.put("/sessions/{session_id}")
async def update_session(
    session_id: str, user_id: str = None, username: str = None
) -> Dict[str, Any]:
    """Update session data."""
    try:
        session_data = await SessionService.update_session(
            session_id, user_id, username
        )
        if session_data is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Session not found"
            )
        return {"session_id": session_id, "data": session_data}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@router.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    """Delete a session."""
    try:
        deleted = await SessionService.delete_session(session_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Session not found"
            )
        return {"status": "success", "session_id": session_id}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )
