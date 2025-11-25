"""SQL query service for MySQL."""

import logging
import time
from typing import List, Dict, Any, Optional

from tortoise import connections
from ..schemas.sql import SQLQueryRequest, SQLQueryResponse

logger = logging.getLogger(__name__)


class SQLService:
    """Service for executing SQL queries on MySQL."""

    @staticmethod
    async def execute_query(request: SQLQueryRequest) -> SQLQueryResponse:
        """
        Execute a SQL query on MySQL.

        Args:
            request: SQL query request with query string and parameters

        Returns:
            SQLQueryResponse with query results
        """
        try:
            # Get MySQL connection
            conn = connections.get("mysql")

            # Add LIMIT clause if not present and max_rows is set
            query = request.query
            if request.max_rows and "LIMIT" not in query.upper():
                query = f"{query.rstrip(';')} LIMIT {request.max_rows}"

            # Execute query with timing
            start_time = time.time()

            # Use parameterized query if params are provided
            # Note: MySQL uses %s for parameters, PostgreSQL uses $1, $2, etc.
            # Tortoise handles this automatically, but we need to ensure proper formatting
            if request.params:
                results = await conn.execute_query_dict(query, request.params)
            else:
                results = await conn.execute_query_dict(query)

            execution_time = (
                time.time() - start_time
            ) * 1000  # Convert to milliseconds

            # Extract column names from first row if available
            columns = None
            if results:
                columns = list(results[0].keys())

            # Limit results if needed
            rows = results[: request.max_rows] if results else []

            return SQLQueryResponse(
                success=True,
                rows=rows,
                row_count=len(rows),
                columns=columns,
                execution_time_ms=round(execution_time, 2),
            )

        except Exception as e:
            logger.error(f"Error executing SQL query: {e}", exc_info=True)
            return SQLQueryResponse(success=False, error=str(e), execution_time_ms=None)
