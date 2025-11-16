from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
import time
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from backend.api.routes import router
from config.settings import settings

# Create FastAPI app
app = FastAPI(
    title="Talent Matching Agent API",
    description="AI-powered talent matching system using Gemini embeddings and GROQ LLM",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add processing time to response headers"""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = f"{process_time:.4f}"
    return response

# Exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors"""
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "Validation Error",
            "detail": exc.errors(),
            "status_code": 422
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal Server Error",
            "detail": str(exc),
            "status_code": 500
        }
    )

# Include routers
app.include_router(router, prefix="/api", tags=["API"])

# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """Root endpoint - API information"""
    return {
        "message": "Talent Matching Agent API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health",
        "endpoints": {
            "matching": "/api/match",
            "analyze_srs": "/api/analyze-srs",
            "batch_match": "/api/batch-match",
            "candidates": "/api/candidates"
        }
    }

# Startup event
@app.on_event("startup")
async def startup_event():
    """Operations to perform on startup"""
    print("🚀 Starting Talent Matching Agent API...")
    print(f"📊 API Documentation: http://localhost:8000/docs")
    
    try:
        settings.validate()
        print("✅ Configuration validated")
    except ValueError as e:
        print(f"⚠️  Configuration warning: {e}")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Operations to perform on shutdown"""
    print("👋 Shutting down Talent Matching Agent API...")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )