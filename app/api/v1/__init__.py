"""
API v1 router - combines all endpoints
"""
from fastapi import APIRouter
from app.api.v1 import analyze, auth, threats, system, proxy

router = APIRouter()

# Include sub-routers
router.include_router(analyze.router, tags=["Analysis"])
router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
router.include_router(threats.router, tags=["Threats"])
router.include_router(system.router, tags=["System"])
router.include_router(proxy.router, tags=["Gateway"])
