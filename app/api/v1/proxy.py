"""
SaaS Proxy Endpoint - Protective Gateway Forwarding
Allows Sentinel to act as a firewall that forwards clean traffic.
"""
from fastapi import APIRouter, Depends, HTTPException, Header, Request, Response
from app.core.security import AnalyzeRequest
from app.api.middleware.rate_limit import rate_limit_dependency
from app.api.v1.analyze import analyzer
from core.auth import get_current_user
from logger import get_logger
import httpx
import json

router = APIRouter()
logger = get_logger(__name__)

@router.post("/protect")
async def protect_gateway(
    request: Request,
    x_target_url: str = Header(..., description="The URL to forward the request to if safe"),
    current_user: str = Depends(get_current_user)
):
    """
    Protective Gateway Proxy:
    1. Validates API Key (via get_current_user)
    2. Scans Body for threats
    3. If BLOCKED: returns threat report
    4. If ALLOWED: forwards request to x-target-url and returns original response
    """
    try:
        # Get body
        body = await request.body()
        payload = body.decode("utf-8") if body else ""
        
        # 1. Analyze for threats
        result = await analyzer.analyze(payload)
        
        if result["threat_detected"]:
            logger.warning(f"SaaS Proxy BLOCKED threat for {current_user} -> {x_target_url}")
            return {
                "status": "blocked",
                "message": "Security threat detected by Sentinel Firewall",
                "threat_details": result
            }
            
        # 2. Forward clean request
        logger.info(f"SaaS Proxy ALLOWED: Forwarding to {x_target_url}")
        
        async with httpx.AsyncClient() as client:
            try:
                # Prepare headers for forwarding (filter out internal headers)
                headers = {k: v for k, v in request.headers.items() 
                           if k.lower() not in ["host", "x-api-key", "x-api-token", "x-target-url"]}
                
                proxy_resp = await client.post(
                    x_target_url,
                    content=body,
                    headers=headers,
                    timeout=30.0
                )
                
                return Response(
                    content=proxy_resp.content,
                    status_code=proxy_resp.status_code,
                    headers=dict(proxy_resp.headers)
                )
                
            except httpx.RequestError as e:
                logger.error(f"Proxy forwarding failed to {x_target_url}: {e}")
                return {
                    "status": "error",
                    "message": f"Failed to reach target server: {x_target_url}",
                    "details": str(e)
                }
                
    except Exception as e:
        logger.error(f"SaaS Proxy internal error: {e}")
        raise HTTPException(status_code=500, detail="Internal firewall proxy error")
