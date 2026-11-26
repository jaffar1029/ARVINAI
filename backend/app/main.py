"""
FastAPI main application entry point.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Import routers
from app.api import auth, skills, learning_paths, assessments, learning_modules, websockets, gap_analysis, notes_rich, chat
from app.config import settings
from app.database import init_db
from app.utils.logger import logger
import asyncio


# Lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    logger.info("Starting Skill Gap Platform API...")
    
    from app.redis_client import REDIS_AVAILABLE
    if REDIS_AVAILABLE:
        logger.info("🚀 Cache Backend: REDIS (Persistent)")
    else:
        logger.warning("⚠️ Cache Backend: IN-MEMORY (Volatile - Fallback Mode)")

    init_db()
    logger.info("Database initialized")
    
    # Start Redis listener for WebSockets
    from app.api.websockets import redis_listener
    asyncio.create_task(redis_listener())
    
    yield
    # Shutdown
    logger.info("Shutting down...")


# Create FastAPI app
app = FastAPI(
    title="ARVIN.AI API",
    description="Personalized Learning Platform with Skill Gap Analysis",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS if not settings.DEBUG else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(skills.router)
app.include_router(learning_paths.router)
app.include_router(assessments.router)
app.include_router(learning_modules.router)
app.include_router(websockets.router)
app.include_router(gap_analysis.router)
app.include_router(notes_rich.router)
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])

# Mount static files for uploads
app.mount("/static", StaticFiles(directory="static"), name="static")


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT,
        "version": "1.0.0",
    }


@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "Skill Gap Platform API", "docs": "/docs", "health": "/health"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=settings.DEBUG)
