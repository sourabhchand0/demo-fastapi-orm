"""SQL query API router endpoints for MySQL."""

import logging
from fastapi import APIRouter, Depends, HTTPException, status

from ..services.sql import SQLService
from ..schemas.sql import SQLQueryRequest, SQLQueryResponse
from core.dependencies import get_database_status

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/mysql/sql", tags=["MySQL SQL"], dependencies=[Depends(get_database_status)]
)


@router.post("/query/", response_model=SQLQueryResponse, status_code=status.HTTP_200_OK)
async def execute_sql_query(request: SQLQueryRequest) -> SQLQueryResponse:
    """
    Execute a raw SQL SELECT query on MySQL database.

    **Security Note**: Only SELECT queries are allowed.
    DROP, DELETE, TRUNCATE, ALTER, CREATE, INSERT, UPDATE operations are blocked.

    **Example Query**:
    ```json
    {
        "query": "SELECT id, name, price FROM products WHERE price > %s AND stock_quantity > %s",
        "params": [100, 10],
        "max_rows": 100
    }
    ```

    **MySQL Parameter Format**: Use %s for parameters (Tortoise will handle conversion).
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
