"""FastAPI application main entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.config import settings
from app.core.exceptions import IntelliSearchException
from app.core.logging import setup_logging
from app.dependencies import RequestIDMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context manager."""
    # Startup
    setup_logging()
    yield
    # Shutdown (if needed)


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    description="RAG-powered company document chatbot backend",
    version="1.0.0",
    debug=settings.debug,
    lifespan=lifespan,
)

# Add request ID middleware
app.add_middleware(RequestIDMiddleware)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler for custom exceptions
@app.exception_handler(IntelliSearchException)
async def intellisearch_exception_handler(request: Request, exc: IntelliSearchException):
    """Handle IntelliSearch custom exceptions."""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"error": exc.message, "details": exc.details},
    )


# Include API routers
app.include_router(api_router)


@app.get("/", tags=["health"])
async def root():
    """Root endpoint for health check."""
    return {"message": "IntelliSearch RAG Backend API", "version": "1.0.0"}


@app.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
