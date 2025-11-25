"""Search document models for Elasticsearch."""

from typing import Optional, Dict, Any, List
from datetime import datetime
from pydantic import BaseModel, Field


class SearchDocument(BaseModel):
    """Base search document model."""

    id: Optional[str] = None
    title: str
    content: str
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Optional[Dict[str, Any]] = None

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}


class SearchQuery(BaseModel):
    """Search query model."""

    query: str
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    from_: int = Field(0, alias="from", ge=0)
    size: int = Field(10, ge=1, le=100)
    highlight: bool = True
