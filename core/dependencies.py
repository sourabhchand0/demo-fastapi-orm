"""Dependency injection utilities for FastAPI."""

from typing import Generator

from fastapi import Depends, HTTPException, status

from .database import db_manager


def get_database_status():
    """Dependency to check if databases are initialized."""
    # For now, just return the manager - actual checks happen in endpoint logic
    return db_manager


def get_redis_client():
    """Dependency to get Redis client."""

    async def _get_redis():
        if not db_manager.redis:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Redis connection not available",
            )
        return db_manager.redis

    return _get_redis


def get_mongodb_client():
    """Dependency to get MongoDB client."""

    async def _get_mongodb():
        if not db_manager.mongodb:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="MongoDB connection not available",
            )
        return db_manager.mongodb

    return _get_mongodb


def get_elasticsearch_client():
    """Dependency to get Elasticsearch client."""

    async def _get_elasticsearch():
        if not db_manager.elasticsearch:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Elasticsearch connection not available",
            )
        return db_manager.elasticsearch

    return _get_elasticsearch
