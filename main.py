"""
Agentic LLM Firewall - Main Entry Point

Professional security firewall with multi-layered threat detection,
LLM-powered analysis, and comprehensive logging.
"""

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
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
    title="AEGIS Agentic Firewall",
    description="Production-ready AI-powered threat detection firewall",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.api.allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "X-API-Key", "X-API-Token", "X-Target-URL"],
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
    
    # Content Security Policy (Bundled React SPA + Google Fonts)
    csp_header = (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self' 'unsafe-inline' fonts.googleapis.com; "
        "font-src 'self' fonts.gstatic.com; "
        "img-src 'self' data: https://ui-avatars.com; "
        "connect-src 'self'"
    )
    response.headers["Content-Security-Policy"] = csp_header
    
    # Strict Transport Security (HTTPS only in production)
    # response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    
    return response

# Include API routers
app.include_router(api_v1_router, prefix="/api/v1", tags=["API v1"])
app.include_router(admin_router, tags=["Admin"])

# Mount React build assets (CSS, JS bundles)
import os
REACT_BUILD_DIR = os.path.join(os.path.dirname(__file__), "static", "react-build")
REACT_INDEX = os.path.join(REACT_BUILD_DIR, "index.html")

# Mount legacy static files (old HTML pages, kept as backup)
try:
    app.mount("/static", StaticFiles(directory="static"), name="static")
    logger.info("Static files mounted at /static")
except Exception as e:
    logger.error(f"Failed to mount static files: {e}")

# Mount React build assets directory
try:
    if os.path.isdir(os.path.join(REACT_BUILD_DIR, "assets")):
        app.mount("/assets", StaticFiles(directory=os.path.join(REACT_BUILD_DIR, "assets")), name="react-assets")
        logger.info("React build assets mounted at /assets")
except Exception as e:
    logger.warning(f"React build assets not found (run 'npm run build' in frontend/): {e}")


def _serve_react():
    """Serve the React SPA index.html."""
    from fastapi.responses import FileResponse
    if os.path.isfile(REACT_INDEX):
        return FileResponse(REACT_INDEX)
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={"error": "Frontend build missing", "detail": "Run 'npm run build' in frontend/"}
    )


@app.get("/health")
async def health_check():
    """System health check endpoint for monitoring & Docker/k8s probes"""
    from core.database import db_manager
    from app.api.v1.analyze import analyzer
    return {
        "status": "healthy",
        "service": "AEGIS Agentic Firewall",
        "version": "2.0.0",
        "database": "connected" if db_manager.check_health() else "unhealthy",
        "ai_engine": analyzer.get_status()
    }


# Root redirect to dashboard
@app.get("/")
async def root():
    """Redirect to dashboard"""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/dashboard")


@app.get("/dashboard")
async def dashboard():
    """Serve React dashboard (or fallback to static HTML)"""
    return _serve_react()


@app.get("/login")
async def login_page():
    """Serve React login page (SPA routing)"""
    return _serve_react()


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


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    msg = "Validation error"
    if errors:
        msg = errors[0].get("msg", "Invalid input")
        if msg.startswith("Value error, "):
            msg = msg.replace("Value error, ", "")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": msg, "errors": errors}
    )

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
