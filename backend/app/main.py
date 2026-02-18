from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.api import router as api_router
from backend.app.auth import router as auth_router
from backend.app.db import init_db
from backend.app.config import settings
from loguru import logger
import logging

# Configure logging
logging.basicConfig(level=settings.LOG_LEVEL)
logger.add(
    "logs/app.log",
    rotation="500 MB",
    retention="10 days",
    level=settings.LOG_LEVEL
)

app = FastAPI(
    title=settings.APP_NAME,
    description="Intelligence system for value betting in football",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Initialize database and services on startup."""
    init_db()
    logger.info(f"{settings.APP_NAME} startup complete")


@app.get("/health", tags=["health"])
async def health():
    """Health check endpoint."""
    return {"status": "ok", "app": settings.APP_NAME}


@app.get("/", tags=["root"])
async def root():
    """API root endpoint."""
    return {
        "app": settings.APP_NAME,
        "version": "1.0.0",
        "docs": "/api/docs",
        "endpoints": {
            "api": "/api",
            "auth": "/api/auth"
        }
    }


# Include routers
app.include_router(auth_router, prefix="/api")
app.include_router(api_router, prefix="/api")


# Error handlers
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger.exception(f"Unhandled exception: {exc}")
    return {
        "detail": "Internal server error",
        "type": type(exc).__name__
    }

