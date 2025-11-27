"""SQL query API router endpoints for PostgreSQL."""

import logging
from fastapi import APIRouter, Depends, HTTPException, status

from ..services.sql import SQLService
from ..schemas.sql import SQLQueryRequest, SQLQueryResponse
from core.dependencies import get_database_status

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/postgres/sql",
    tags=["PostgreSQL SQL"],
    dependencies=[Depends(get_database_status)],
)


@router.post("/query/", response_model=SQLQueryResponse, status_code=status.HTTP_200_OK)
async def execute_sql_query(request: SQLQueryRequest) -> SQLQueryResponse:
    """
    Execute a raw SQL SELECT query on PostgreSQL database.

    **Security Note**: Only SELECT queries are allowed.
    DROP, DELETE, TRUNCATE, ALTER, CREATE, INSERT, UPDATE operations are blocked.

    **Example Query**:
    ```json
    {
        "query": "SELECT id, name, email FROM users WHERE age > $1",
        "params": [25],
        "max_rows": 100
    }
    ```

    **PostgreSQL Parameter Format**: Use $1, $2, $3, etc. for parameters.
    """
    try:
        result = await SQLService.execute_query(request)

        if not result.success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.error or "Query execution failed",
            )

        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error executing SQL query: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to execute query: {str(e)}",
        )
