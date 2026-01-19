"""
Analyze endpoint - Main threat detection API
"""
from fastapi import APIRouter, Depends, HTTPException
from app.core.security import AnalyzeRequest
from app.api.middleware.rate_limit import rate_limit_dependency
from app.risk_engine.analyzer import TwoTierAnalyzer
from logger import get_logger

from core.auth import get_current_user

router = APIRouter()
logger = get_logger(__name__)

# Initialize analyzer (singleton)
analyzer = TwoTierAnalyzer()


@router.post("/analyze", dependencies=[Depends(rate_limit_dependency)])
async def analyze_threat(
    request: AnalyzeRequest,
    current_user: str = Depends(get_current_user)
):
    """
    Analyze input for security threats using two-tier detection
    
    **Authentication Required** (X-API-Key or X-API-Token)
    - threat_detected: boolean
    - verdict: ALLOW/BLOCKED
    - severity: SAFE/LOW/MEDIUM/HIGH/CRITICAL
    - confidence: 0.0-1.0
    - detection_method: RULE_BASED/AI_FAST
    - details: explanation
    """
    try:
        result = await analyzer.analyze(request.payload)
        
        # Log threat detections
        if result["threat_detected"]:
            logger.warning(
                f"Threat detected: {result['threat_type']} "
                f"(confidence: {result['confidence']}, "
                f"source: {request.source_ip or 'unknown'})"
            )
        
        return result
        
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        raise HTTPException(
            status_code=500,
            detail="Analysis failed. Please try again."
        )
