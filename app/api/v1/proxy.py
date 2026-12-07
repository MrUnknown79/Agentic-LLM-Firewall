"""
SaaS Proxy Endpoint - Protective Gateway Forwarding
Allows AEGIS to act as a firewall that forwards clean traffic.
"""
from fastapi import APIRouter, Depends, HTTPException, Header, Request, Response
from app.api.v1.analyze import analyzer
from core.auth import get_current_user
from logger import get_logger
from urllib.parse import urlparse
import ipaddress
import socket
import os
import httpx

router = APIRouter()
logger = get_logger(__name__)

# Persistent HTTP client pool for low-latency forwarding
_proxy_client: httpx.AsyncClient | None = None

def _get_proxy_client() -> httpx.AsyncClient:
    global _proxy_client
    if _proxy_client is None or _proxy_client.is_closed:
        _proxy_client = httpx.AsyncClient(
            timeout=30.0,
            limits=httpx.Limits(max_keepalive_connections=20, max_connections=50),
        )
    return _proxy_client

def _validate_target_url(target_url: str) -> None:
    """Validate x-target-url to prevent SSRF against internal/metadata networks."""
    parsed = urlparse(target_url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise HTTPException(status_code=400, detail="Invalid x-target-url scheme or host")

    if os.getenv("ALLOW_PRIVATE_PROXY_TARGETS", "false").lower() == "true":
        return

    host = parsed.hostname.lower()
    if host in ("localhost", "127.0.0.1", "::1", "0.0.0.0"):
        raise HTTPException(status_code=403, detail="Target host blocked by SSRF policy")

    try:
        infos = socket.getaddrinfo(host, None)
        for info in infos:
            ip = ipaddress.ip_address(info[4][0])
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
                raise HTTPException(status_code=403, detail="Target IP blocked by SSRF policy")
    except socket.gaierror:
        raise HTTPException(status_code=400, detail="Unable to resolve x-target-url host")

@router.post("/protect")
async def protect_gateway(
    request: Request,
    x_target_url: str = Header(..., description="The URL to forward the request to if safe"),
    current_user: str = Depends(get_current_user)
):
    """
    Protective Gateway Proxy:
    1. Validates API Key (via get_current_user)
    2. Validates target URL against SSRF policy
    3. Scans Body for threats
    4. If BLOCKED: returns threat report
    5. If ALLOWED: forwards request via pooled client to x-target-url
    """
    _validate_target_url(x_target_url)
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
                "message": "Security threat detected by AEGIS Firewall",
                "threat_details": result
            }
            
        # 2. Forward clean request using pooled connection
        logger.info(f"SaaS Proxy ALLOWED: Forwarding to {x_target_url}")
        client = _get_proxy_client()
        try:
            headers = {k: v for k, v in request.headers.items() 
                       if k.lower() not in ["host", "x-api-key", "x-api-token", "x-target-url"]}
            
            proxy_resp = await client.post(
                x_target_url,
                content=body,
                headers=headers,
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
                
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"SaaS Proxy internal error: {e}")
        raise HTTPException(status_code=500, detail="Internal firewall proxy error")
