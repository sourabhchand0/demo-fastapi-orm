"""Custom exceptions for Demo FastAPI ORM."""

from typing import Any, Dict, Optional


class WIORMException(Exception):
    """Base exception for Demo FastAPI ORM."""

    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class DatabaseConnectionError(WIORMException):
    """Exception raised when database connection fails."""

    pass


class ValidationError(WIORMException):
    """Exception raised when data validation fails."""

    pass


class NotFoundError(WIORMException):
    """Exception raised when requested resource is not found."""

    pass


class ConflictError(WIORMException):
    """Exception raised when operation conflicts with existing data."""

    pass


class ExternalServiceError(WIORMException):
    """Exception raised when external service call fails."""

    pass


class ConfigurationError(WIORMException):
    """Exception raised when configuration is invalid."""

    pass
