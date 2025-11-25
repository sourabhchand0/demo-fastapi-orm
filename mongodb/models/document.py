"""Document models for MongoDB."""

from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


class LogEntry(BaseModel):
    """Log entry document model."""

    user_id: Optional[str] = None
    level: str = Field(..., pattern="^(INFO|WARN|ERROR|DEBUG)$")
    message: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Optional[Dict[str, Any]] = None

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}


class AnalyticsEvent(BaseModel):
    """Analytics event document model."""

    event_type: str
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    properties: Optional[Dict[str, Any]] = None
    location: Optional[Dict[str, float]] = None  # GeoJSON format

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}
