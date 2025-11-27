"""SQL query schemas for PostgreSQL."""

from typing import Optional, List, Any, Dict
from pydantic import BaseModel, Field, field_validator


class SQLQueryRequest(BaseModel):
    """Request model for SQL query execution."""

    query: str = Field(..., description="SQL query to execute")
    params: Optional[List[Any]] = Field(
        default=None, description="Query parameters for parameterized queries"
    )
    max_rows: int = Field(
        default=1000, ge=1, le=10000, description="Maximum number of rows to return"
    )

    @field_validator("query")
    @classmethod
    def validate_query(cls, v: str) -> str:
        """Validate SQL query."""
        if not v or not v.strip():
            raise ValueError("Query cannot be empty")

        # Basic security: prevent dangerous operations
        query_upper = v.strip().upper()
        dangerous_keywords = [
            "DROP",
            "DELETE",
            "TRUNCATE",
            "ALTER",
            "CREATE",
            "INSERT",
            "UPDATE",
        ]

        # Allow SELECT queries and some safe operations
        if not query_upper.startswith("SELECT"):
            # Check if it's a dangerous operation
            for keyword in dangerous_keywords:
                if keyword in query_upper:
                    raise ValueError(
                        f"Operation '{keyword}' is not allowed. Only SELECT queries are permitted."
                    )

        return v.strip()


class SQLQueryResponse(BaseModel):
    """Response model for SQL query execution."""

    success: bool
    rows: List[Dict[str, Any]] = Field(default_factory=list)
    row_count: int = 0
    columns: Optional[List[str]] = None
    execution_time_ms: Optional[float] = None
    error: Optional[str] = None
