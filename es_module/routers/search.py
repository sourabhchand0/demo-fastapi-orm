"""Search API router endpoints."""

import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status

from ..services.search import SearchService
from ..models.search import SearchDocument, SearchQuery
from core.dependencies import get_database_status


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/elasticsearch",
    tags=["Elasticsearch"],
    dependencies=[Depends(get_database_status)],
)


@router.post("/index/", status_code=status.HTTP_201_CREATED)
async def index_document(document: SearchDocument):
    """Index a document."""
    try:
        doc_id = await SearchService.index_document(document)
        return {"status": "success", "document_id": doc_id}
    except Exception as e:
        logger.error(f"Error indexing document: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@router.post("/search/")
async def search_documents(search_query: SearchQuery):
    """Search documents."""
    try:
        results = await SearchService.search_documents(search_query)
        return results
    except Exception as e:
        logger.error(f"Error searching documents: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@router.post("/bulk/", status_code=status.HTTP_201_CREATED)
async def bulk_index(documents: List[SearchDocument]):
    """Bulk index documents."""
    try:
        result = await SearchService.bulk_index(documents)
        return {"status": "success", "result": result}
    except Exception as e:
        logger.error(f"Error bulk indexing: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@router.get("/agg/")
async def get_aggregations():
    """Get aggregations and analytics."""
    try:
        aggregations = await SearchService.get_aggregations()
        return aggregations
    except Exception as e:
        logger.error(f"Error getting aggregations: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )
