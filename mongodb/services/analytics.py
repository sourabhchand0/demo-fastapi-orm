"""Analytics service using MongoDB."""

import logging
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from motor.motor_asyncio import AsyncIOMotorDatabase

from ..models.document import LogEntry, AnalyticsEvent
from core.database import db_manager


logger = logging.getLogger(__name__)


class AnalyticsService:
    """Service for MongoDB analytics operations."""

    @staticmethod
    def get_database() -> Optional[AsyncIOMotorDatabase]:
        """Get MongoDB database instance."""
        return db_manager.get_mongo_database()

    @staticmethod
    async def create_log_entry(log_entry: LogEntry) -> str:
        """Create a log entry."""
        db = AnalyticsService.get_database()
        if db is None:
            raise ConnectionError("MongoDB connection not available")

        try:
            result = await db.logs.insert_one(log_entry.model_dump())
            logger.info(f"Created log entry: {result.inserted_id}")
            return str(result.inserted_id)
        except Exception as e:
            logger.error(f"Error creating log entry: {e}")
            raise

    @staticmethod
    async def get_logs(
        user_id: Optional[str] = None,
        level: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """Query logs with filters."""
        db = AnalyticsService.get_database()
        if db is None:
            raise ConnectionError("MongoDB connection not available")

        try:
            query: Dict[str, Any] = {}
            if user_id:
                query["user_id"] = user_id
            if level:
                query["level"] = level
            if start_date or end_date:
                query["timestamp"] = {}
                if start_date:
                    query["timestamp"]["$gte"] = start_date
                if end_date:
                    query["timestamp"]["$lte"] = end_date

            cursor = db.logs.find(query).sort("timestamp", -1).limit(limit)
            raw_logs = await cursor.to_list(length=limit)

            # Convert MongoDB documents to JSON-serializable dictionaries
            logs = []
            for log in raw_logs:
                # Convert ObjectId to string
                if "_id" in log:
                    log["_id"] = str(log["_id"])
                # Convert datetime objects to ISO strings
                if "timestamp" in log and hasattr(log["timestamp"], "isoformat"):
                    log["timestamp"] = log["timestamp"].isoformat()
                logs.append(log)

            return logs
        except Exception as e:
            logger.error(f"Error querying logs: {e}")
            raise

    @staticmethod
    async def create_analytics_event(event: AnalyticsEvent) -> str:
        """Create an analytics event."""
        db = AnalyticsService.get_database()
        if db is None:
            raise ConnectionError("MongoDB connection not available")

        try:
            result = await db.analytics.insert_one(event.model_dump())
            logger.info(f"Created analytics event: {result.inserted_id}")
            return str(result.inserted_id)
        except Exception as e:
            logger.error(f"Error creating analytics event: {e}")
            raise

    @staticmethod
    async def aggregate_analytics(
        event_type: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        group_by: str = "hour",
    ) -> List[Dict[str, Any]]:
        """Aggregate analytics data."""
        db = AnalyticsService.get_database()
        if db is None:
            raise ConnectionError("MongoDB connection not available")

        try:
            match_stage: Dict[str, Any] = {}
            if event_type:
                match_stage["event_type"] = event_type
            if start_date or end_date:
                match_stage["timestamp"] = {}
                if start_date:
                    match_stage["timestamp"]["$gte"] = start_date
                if end_date:
                    match_stage["timestamp"]["$lte"] = end_date

            # Group by time period
            if group_by == "hour":
                group_format = {
                    "$dateToString": {"format": "%Y-%m-%d %H:00", "date": "$timestamp"}
                }
            elif group_by == "day":
                group_format = {
                    "$dateToString": {"format": "%Y-%m-%d", "date": "$timestamp"}
                }
            else:
                group_format = {
                    "$dateToString": {"format": "%Y-%m-%d %H:00", "date": "$timestamp"}
                }

            pipeline = [
                {"$match": match_stage},
                {
                    "$group": {
                        "_id": group_format,
                        "count": {"$sum": 1},
                        "event_types": {"$addToSet": "$event_type"},
                    }
                },
                {"$sort": {"_id": 1}},
            ]

            cursor = db.analytics.aggregate(pipeline)
            results = await cursor.to_list(length=None)
            return results
        except Exception as e:
            logger.error(f"Error aggregating analytics: {e}")
            raise
