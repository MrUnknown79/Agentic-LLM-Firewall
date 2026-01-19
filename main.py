"""
Agentic LLM Firewall - Main Entry Point

Professional security firewall with multi-layered threat detection,
LLM-powered analysis, and comprehensive logging.
"""

from fastapi import FastAPI, Request, status
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import router as api_v1_router
from app.api.v1.admin import router as admin_router
from logger import get_logger, FirewallLogger
from config import config

# Initialize logging
FirewallLogger()
logger = get_logger(__name__)

# Create FastAPI application
app = FastAPI(
    title="SENTINEL Agentic Firewall",
    description="Production-ready AI-powered threat detection firewall",
    version="2.0.0",
    docs_url=None,  # Disabled for security
    redoc_url=None  # Disabled for security
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add security headers middleware
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    """Add security headers to all responses"""
    response = await call_next(request)
    
    # Prevent XSS attacks
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    
    # Content Security Policy (Allow CDNs for Tailwind, Lucide, Charts, Fonts)
    csp_header = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' cdn.tailwindcss.com cdnjs.cloudflare.com; "
        "style-src 'self' 'unsafe-inline' fonts.googleapis.com; "
        "font-src 'self' fonts.gstatic.com; "
        "img-src 'self' data:; "
        "connect-src 'self'"
    )
    response.headers["Content-Security-Policy"] = csp_header
    
    # Strict Transport Security (HTTPS only in production)
    # response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    
    return response

# Include API routers
app.include_router(api_v1_router, prefix="/api/v1", tags=["API v1"])
app.include_router(admin_router, tags=["Admin"])

# Mount static files for dashboard
try:
    app.mount("/static", StaticFiles(directory="static"), name="static")
    logger.info("Static files mounted at /static")
except Exception as e:
    logger.error(f"Failed to mount static files: {e}")

# Root redirect to dashboard
@app.get("/")
async def root():
    """Redirect to dashboard"""
    return {
        "name": "SENTINEL Agentic Firewall",
        "version": "2.0.0",
        "status": "operational"
    }


@app.get("/dashboard")
async def dashboard():
    """Serve dashboard HTML"""
    from fastapi.responses import FileResponse
    return FileResponse("static/dashboard.html")


@app.on_event("startup")
async def startup_event():
    """Application startup event handler."""
    logger.info("=" * 60)
    logger.info("Agentic LLM Firewall Starting")
    logger.info("=" * 60)
    logger.info(f"API Server: http://{config.api.host}:{config.api.port}")
    logger.info(f"Dashboard: http://{config.api.host}:{config.api.port}/dashboard")
    logger.info(f"API Docs: http://{config.api.host}:{config.api.port}/api/docs")
    logger.info("=" * 60)


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event handler."""
    logger.info("Agentic LLM Firewall shutting down")


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Global exception handler for unhandled errors.
    
    Args:
        request: FastAPI request
        exc: Exception that occurred
        
    Returns:
        JSON error response
    """
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal server error",
            "detail": "An unexpected error occurred"
        }
    )





if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting server in development mode")
    
    uvicorn.run(
        app,
        host=config.api.host,
        port=config.api.port,
        log_level="info",
        access_log=True
    )
