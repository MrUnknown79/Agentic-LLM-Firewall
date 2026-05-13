"""
API endpoints for the firewall system.

Provides secure REST API with input validation, error handling,
and professional logging.
"""

from fastapi import APIRouter, HTTPException, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, Any
from risk_engine.analyzer import RiskAnalyzer
from core.alert_manager import AlertManager
from logger import get_logger
from config import config
import psutil
import requests
from core.database import db_manager
from core.auth import authenticate_user, register_user, verify_token, get_current_user
from fastapi import Depends

logger = get_logger(__name__)

router = APIRouter()
analyzer = RiskAnalyzer()
alert_manager = AlertManager()


class LoginRequest(BaseModel):
    """Request model for login."""
    email: str
    password: str

class RegisterRequest(BaseModel):
    """Request model for registration."""
    email: str
    password: str


@router.post("/login")
async def login(body: LoginRequest):
    """
    Authenticate user and return a token.
    """
    token = authenticate_user(body.email, body.password)
    if token:
        logger.info(f"Login successful: {body.email}")
        return {"token": token}
    
    logger.warning(f"Login failed for: {body.email}")
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid email or password"
    )

@router.post("/register")
async def register(body: RegisterRequest):
    """
    Register a new user.
    """
    try:
        register_user(body.email, body.password)
        return {"message": "Registration successful"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.get("/setup-status")
async def get_setup_status():
    """
    Check if the system has been initialized with at least one user.
    """
    initialized = db_manager.has_users()
    return {"initialized": initialized}
    try:
        register_user(body.email, body.password)
        logger.info(f"User registered: {body.email}")
        return {"message": "Registration successful"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Registration error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed"
        )


@router.get("/verify-token")
async def verify_auth_token(token: str):
    """Verify if a token is still valid."""
    is_valid = verify_token(token)
    return {"valid": is_valid}


class AnalysisRequest(BaseModel):
    """Request model for text analysis with validation."""
    
    text: str = Field(..., min_length=1, max_length=10000)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    @validator('text')
    def validate_text(cls, v):
        """Validate and sanitize text input."""
        if not v or not v.strip():
            raise ValueError("Text cannot be empty or whitespace only")
        return v.strip()
    
    @validator('metadata')
    def validate_metadata(cls, v):
        """Validate metadata structure."""
        if not isinstance(v, dict):
            raise ValueError("Metadata must be a dictionary")
        # Limit metadata size
        if len(str(v)) > 1000:
            raise ValueError("Metadata too large")
        return v


class ErrorResponse(BaseModel):
    """Standard error response model."""
    
    error: str
    detail: Optional[str] = None
    status_code: int


@router.post("/analyze")
async def analyze_text(request: Request, body: AnalysisRequest):
    """
    Analyze text input for security threats.
    
    Args:
        request: FastAPI request object
        body: Analysis request with text and metadata
        
    Returns:
        Analysis result with verdict and risk score
        
    Raises:
        HTTPException: On validation or processing errors
    """
    try:
        # Get client IP
        client_ip = request.client.host if request.client else "Unknown"
        logger.info(f"Analysis request from {client_ip}")
        
        # Validate input length
        if len(body.text) > config.security.max_input_length:
            logger.warning(f"Input exceeds max length from {client_ip}")
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"Input exceeds maximum length of {config.security.max_input_length} characters"
            )
        
        # Perform analysis
        result = await analyzer.analyze(body.text)
        
        # Create alert if blocked or flagged
        if result["verdict"] != "ALLOW":
            try:
                # Determine severity based on risk score
                risk_score = result['risk_score']
                if risk_score >= 0.85:
                    severity = "CRITICAL"
                elif risk_score >= 0.60:
                    severity = "HIGH"
                elif risk_score >= 0.30:
                    severity = "MEDIUM"
                else:
                    severity = "LOW"
                
                # Get blocked reasons
                blocked_reasons = result["policy_details"].get("blocked_reasons", ["Suspicious Activity"])
                title = blocked_reasons[0] if blocked_reasons else "Security Threat Detected"
                
                # Truncate payload for display
                payload_display = body.text[:config.security.max_payload_display]
                if len(body.text) > config.security.max_payload_display:
                    payload_display += "..."
                
                alert_manager.add_alert(
                    title=title,
                    severity=severity,
                    source=f"{client_ip} (Ingress)",
                    payload=payload_display,
                    desc=f"Blocked by policy engine. Risk Score: {result['risk_score']:.2f}"
                )
                
                logger.info(f"Alert created for {client_ip}: {severity} - {title}")
            
            except Exception as e:
                logger.error(f"Failed to create alert: {e}")
                # Continue even if alert creation fails
        
        return result
    
    except ValueError as e:
        logger.warning(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Analysis error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error during analysis"
        )


@router.get("/alerts")
async def get_alerts(status: Optional[str] = None, user: str = Depends(get_current_user)):
    """
    Retrieve security alerts with optional status filter.
    
    Args:
        status: Optional status filter ('active' or 'resolved')
        
    Returns:
        List of alerts
        
    Raises:
        HTTPException: On validation errors
    """
    try:
        if status and status not in ('active', 'resolved'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Status must be 'active' or 'resolved'"
            )
        
        alerts = alert_manager.get_alerts(status)
        logger.debug(f"Retrieved {len(alerts)} alerts (status={status})")
        return alerts
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving alerts: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve alerts"
        )


@router.post("/alerts/{alert_id}/action")
async def take_action(alert_id: str, action: str, user: str = Depends(get_current_user)):
    """
    Take action on a security alert.
    
    Args:
        alert_id: Alert identifier
        action: Action to take ('QUARANTINE' or 'WHITELIST')
        
    Returns:
        Updated alert details
        
    Raises:
        HTTPException: On validation or processing errors
    """
    try:
        if action not in ('QUARANTINE', 'WHITELIST'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Action must be 'QUARANTINE' or 'WHITELIST'"
            )
        
        alert = alert_manager.update_alert_status(alert_id, action)
        
        if not alert:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Alert not found: {alert_id}"
            )
        
        logger.info(f"Action taken on alert {alert_id}: {action}")
        return alert
    
    except ValueError as e:
        logger.warning(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating alert {alert_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update alert"
        )


@router.get("/health")
async def health_check(user: str = Depends(get_current_user)):
    """
    Detailed health check including system telemetry and connector status.
    """
    try:
        # System Telemetry
        cpu_usage = psutil.cpu_percent()
        memory = psutil.virtual_memory()
        
        # Component Health
        db_healthy = db_manager.check_health()
        analysis_health = analyzer.check_health()
        
        # Connector Health (n8n)
        n8n_status = "unknown"
        if config.connectors.n8n_url:
            try:
                # Use standard n8n health endpoint
                health_url = config.connectors.n8n_url.rstrip('/') + '/healthz'
                response = requests.get(health_url, timeout=2.0)
                n8n_status = "operational" if response.status_code == 200 else "error"
            except Exception:
                n8n_status = "unreachable"
        
        return {
            "status": "healthy" if db_healthy and analysis_health["status"] == "operational" else "degraded",
            "version": "1.0.0",
            "telemetry": {
                "cpu_load_percent": cpu_usage,
                "memory_usage_percent": memory.percent,
                "memory_available_mb": memory.available // (1024 * 1024)
            },
            "components": {
                "api": "operational",
                "database": "operational" if db_healthy else "error",
                "risk_analyzer": analysis_health
            },
            "connectors": {
                "n8n": n8n_status
            }
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return JSONResponse(
            status_code=500,
            content={"status": "error", "detail": str(e)}
        )



