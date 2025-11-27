"""Main FastAPI application for WI ORM MS."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse

from core.config import settings
from core.database import init_databases, close_databases
from core.exceptions import WIORMException


# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup and shutdown events."""
    # Startup
    logger.info("Starting Demo FastAPI ORM application...")
    try:
        await init_databases()
        logger.info("Application startup complete")
    except Exception as e:
        logger.error(f"Failed to initialize some databases: {e}")
        logger.warning("Application will continue - some endpoints may return 503")
        # Don't raise - allow database failures to prevent app startup

    yield

    # Shutdown
    logger.info("Shutting down Demo FastAPI ORM application...")
    try:
        await close_databases()
        logger.info("Application shutdown complete")
    except Exception as e:
        logger.error(f"Error during shutdown: {e}")


# Create FastAPI application
app = FastAPI(
    title="Demo FastAPI ORM",
    description="FastAPI Multi-Database ORM Demo - PostgreSQL, MySQL, MongoDB, Redis, Elasticsearch",
    version="0.1.0",
    openapi_url=f"{settings.api_v1_prefix}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add trusted host middleware (for production)
if not settings.debug:
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["*"],  # Configure appropriately for production
    )


# Global exception handler
@app.exception_handler(WIORMException)
async def wiorm_exception_handler(request: Request, exc: WIORMException):
    """Handle custom WI ORM exceptions."""
    return JSONResponse(
        status_code=400,
        content={
            "error": "WIORMException",
            "message": exc.message,
            "details": exc.details,
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "InternalServerError",
            "message": "An unexpected error occurred",
        },
    )


# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """Basic health check endpoint."""
    return {
        "status": "healthy",
        "service": "demo-fastapi-orm",
        "version": "0.1.0",
        "databases": settings.enabled_databases,
    }


# API v1 router will be included here as modules are implemented
@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with service information."""
    return {
        "service": "Demo FastAPI ORM",
        "description": "FastAPI Multi-Database ORM Demo - PostgreSQL, MySQL, MongoDB, Redis, Elasticsearch",
        "version": "0.1.0",
        "docs": "/docs",
        "health": "/health",
        "api_v1": settings.api_v1_prefix,
    }


# Include PostgreSQL module routers
from postgres_module.routers.user import router as postgres_user_router
from postgres_module.routers.sql import router as postgres_sql_router

app.include_router(postgres_user_router, prefix=settings.api_v1_prefix)
app.include_router(postgres_sql_router, prefix=settings.api_v1_prefix)

# Include MySQL module routers
from mysql_module.routers.product import router as mysql_product_router
from mysql_module.routers.order import router as mysql_order_router
from mysql_module.routers.sql import router as mysql_sql_router

app.include_router(mysql_product_router, prefix=settings.api_v1_prefix)
app.include_router(mysql_order_router, prefix=settings.api_v1_prefix)
app.include_router(mysql_sql_router, prefix=settings.api_v1_prefix)

# Include Redis module router (renamed to redis_module)
from redis_module.routers.cache import router as redis_cache_router

app.include_router(redis_cache_router, prefix=settings.api_v1_prefix)

# Include MongoDB module router
from mongodb_module.routers.logs import router as mongodb_logs_router

app.include_router(mongodb_logs_router, prefix=settings.api_v1_prefix)

# Include Elasticsearch module router (renamed to es_module)
from es_module.routers.search import router as elasticsearch_search_router

app.include_router(elasticsearch_search_router, prefix=settings.api_v1_prefix)
