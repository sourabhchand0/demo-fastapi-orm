"""Logs and Analytics API router endpoints."""

import logging
from typing import Optional, List
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status

from ..services.analytics import AnalyticsService
from ..models.document import LogEntry, AnalyticsEvent
from core.dependencies import get_database_status


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/mongodb", tags=["MongoDB"], dependencies=[Depends(get_database_status)]
)


@router.post("/logs/", status_code=status.HTTP_201_CREATED)
async def create_log(log_entry: LogEntry):
    """Create a log entry."""
    try:
        log_id = await AnalyticsService.create_log_entry(log_entry)
        return {"status": "success", "log_id": log_id}
    except Exception as e:
        logger.error(f"Error creating log: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@router.get("/logs/")
async def get_logs(
    user_id: Optional[str] = Query(None),
    level: Optional[str] = Query(None, pattern="^(INFO|WARN|ERROR|DEBUG)$"),
    limit: int = Query(100, ge=1, le=1000),
) -> List[dict]:
    """Query logs with filters."""
    try:
        logs = await AnalyticsService.get_logs(
            user_id=user_id, level=level, limit=limit
        )
        return logs
    except Exception as e:
        logger.error(f"Error querying logs: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@router.post("/analytics/", status_code=status.HTTP_201_CREATED)
async def create_analytics_event(event: AnalyticsEvent):
    """Store analytics data."""
    try:
        event_id = await AnalyticsService.create_analytics_event(event)
        return {"status": "success", "event_id": event_id}
    except Exception as e:
        logger.error(f"Error creating analytics event: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@router.get("/analytics/")
async def aggregate_analytics(
    event_type: Optional[str] = Query(None),
    group_by: str = Query("hour", pattern="^(hour|day)$"),
) -> List[dict]:
    """Aggregate analytics data."""
    try:
        results = await AnalyticsService.aggregate_analytics(
            event_type=event_type, group_by=group_by
        )
        return results
    except Exception as e:
        logger.error(f"Error aggregating analytics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )
