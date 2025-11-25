"""Search service using Elasticsearch."""

import logging
from typing import List, Dict, Any, Optional

# Import from elasticsearch package (not our local es_module)
from elasticsearch import AsyncElasticsearch

from ..models.search import SearchDocument, SearchQuery
from core.database import db_manager


logger = logging.getLogger(__name__)

INDEX_NAME = "wi_orm_documents"


class SearchService:
    """Service for Elasticsearch operations."""

    @staticmethod
    def get_client() -> Optional[AsyncElasticsearch]:
        """Get Elasticsearch client."""
        return db_manager.elasticsearch

    @staticmethod
    async def create_index():
        """Create search index with mappings."""
        client = SearchService.get_client()
        if client is None:
            raise ConnectionError("Elasticsearch connection not available")

        try:
            if await client.indices.exists(index=INDEX_NAME):
                logger.info(f"Index {INDEX_NAME} already exists")
                return

            mapping = {
                "mappings": {
                    "properties": {
                        "title": {"type": "text", "analyzer": "standard"},
                        "content": {"type": "text", "analyzer": "standard"},
                        "category": {"type": "keyword"},
                        "tags": {"type": "keyword"},
                        "created_at": {"type": "date"},
                        "metadata": {"type": "object", "enabled": True},
                    }
                }
            }

            await client.indices.create(index=INDEX_NAME, body=mapping)
            logger.info(f"Created index: {INDEX_NAME}")
        except Exception as e:
            logger.error(f"Error creating index: {e}")
            raise

    @staticmethod
    async def index_document(document: SearchDocument) -> str:
        """Index a document."""
        client = SearchService.get_client()
        if client is None:
            raise ConnectionError("Elasticsearch connection not available")

        try:
            await SearchService.create_index()

            doc_dict = document.model_dump(exclude={"id"})
            if document.id:
                result = await client.index(
                    index=INDEX_NAME, id=document.id, body=doc_dict
                )
            else:
                result = await client.index(index=INDEX_NAME, body=doc_dict)

            logger.info(f"Indexed document: {result['_id']}")
            return result["_id"]
        except Exception as e:
            logger.error(f"Error indexing document: {e}")
            raise

    @staticmethod
    async def search_documents(search_query: SearchQuery) -> Dict[str, Any]:
        """Search documents."""
        client = SearchService.get_client()
        if client is None:
            raise ConnectionError("Elasticsearch connection not available")

        try:
            query_body: Dict[str, Any] = {
                "query": {
                    "bool": {
                        "must": [
                            {
                                "multi_match": {
                                    "query": search_query.query,
                                    "fields": ["title^2", "content"],
                                    "type": "best_fields",
                                }
                            }
                        ]
                    }
                },
                "from": search_query.from_,
                "size": search_query.size,
            }

            # Add filters
            if search_query.category or search_query.tags:
                filters = []
                if search_query.category:
                    filters.append({"term": {"category": search_query.category}})
                if search_query.tags:
                    filters.append({"terms": {"tags": search_query.tags}})
                query_body["query"]["bool"]["filter"] = filters

            # Add highlighting
            if search_query.highlight:
                query_body["highlight"] = {"fields": {"title": {}, "content": {}}}

            result = await client.search(index=INDEX_NAME, body=query_body)
            return result
        except Exception as e:
            logger.error(f"Error searching documents: {e}")
            raise

    @staticmethod
    async def bulk_index(documents: List[SearchDocument]) -> Dict[str, Any]:
        """Bulk index documents."""
        client = SearchService.get_client()
        if client is None:
            raise ConnectionError("Elasticsearch connection not available")

        try:
            await SearchService.create_index()

            actions = []
            for doc in documents:
                action = {"index": {"_index": INDEX_NAME}}
                if doc.id:
                    action["index"]["_id"] = doc.id
                actions.append(action)
                actions.append(doc.model_dump(exclude={"id"}))

            result = await client.bulk(body=actions)
            logger.info(f"Bulk indexed {len(documents)} documents")
            return result
        except Exception as e:
            logger.error(f"Error bulk indexing: {e}")
            raise

    @staticmethod
    async def get_aggregations() -> Dict[str, Any]:
        """Get aggregations for analytics."""
        client = SearchService.get_client()
        if client is None:
            raise ConnectionError("Elasticsearch connection not available")

        try:
            query_body = {
                "size": 0,
                "aggs": {
                    "by_category": {"terms": {"field": "category", "size": 10}},
                    "by_date": {
                        "date_histogram": {
                            "field": "created_at",
                            "calendar_interval": "day",
                        }
                    },
                },
            }

            result = await client.search(index=INDEX_NAME, body=query_body)
            return result.get("aggregations", {})
        except Exception as e:
            logger.error(f"Error getting aggregations: {e}")
            raise
