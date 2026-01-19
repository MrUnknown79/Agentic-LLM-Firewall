"""
System Control Endpoints - Health, Toggles, and Admin Actions
"""
from fastapi import APIRouter, HTTPException
from typing import Optional
from pydantic import BaseModel
from app.api.v1.analyze import analyzer
from logger import get_logger

router = APIRouter()
logger = get_logger(__name__)

class ToggleRequest(BaseModel):
    enabled: bool

class AdminActionRequest(BaseModel):
    payload: str
    reason: Optional[str] = "Admin manual action"

@router.get("/system/status")
async def get_system_status():
    """Get real-time status of firewall detection tiers"""
    try:
        return analyzer.get_status()
    except Exception as e:
        logger.error(f"Failed to get system status: {e}")
        raise HTTPException(status_code=500, detail="Internal status failure")

@router.post("/system/toggle-ai")
async def toggle_ai_tier(request: ToggleRequest):
    """Enable or disable the AI analysis tier at runtime"""
    try:
        current_state = analyzer.toggle_ai(request.enabled)
        return {
            "status": "success",
            "ai_enabled": current_state,
            "message": f"AI Tier {'enabled' if current_state else 'disabled'}"
        }
    except Exception as e:
        logger.error(f"Failed to toggle AI tier: {e}")
        raise HTTPException(status_code=500, detail="Toggle failed")

@router.post("/system/whitelist")
async def whitelist_pattern(request: AdminActionRequest):
    """Add a trusted payload to the global whitelist"""
    try:
        success = analyzer.whitelist.add(request.payload)
        if success:
            logger.info(f"ADMIN ACTION: Payload whitelisted - {request.reason}")
            return {"status": "success", "message": "Pattern added to whitelist."}
        raise HTTPException(status_code=400, detail="Invalid pattern")
    except Exception as e:
        logger.error(f"Whitelist action failed: {e}")
        raise HTTPException(status_code=500, detail="Internal error")

@router.post("/system/quarantine")
async def quarantine_threat(request: AdminActionRequest):
    """Flag a payload for quarantine (audit review)"""
    try:
        # For MVP, we just log this as a high-priority audit event
        logger.warning(f"QUARANTINE ACTION: Payload flagged for review - {request.reason}")
        return {"status": "success", "message": "Payload quarantined for review."}
    except Exception as e:
        logger.error(f"Quarantine action failed: {e}")
        raise HTTPException(status_code=500, detail="Internal error")
