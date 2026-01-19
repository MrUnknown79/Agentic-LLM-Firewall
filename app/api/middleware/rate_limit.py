"""
Rate limiting middleware for API endpoints
"""
from fastapi import HTTPException, Request
from collections import defaultdict
from datetime import datetime, timedelta
from typing import Dict, List
import asyncio


class RateLimiter:
    """
    Simple in-memory rate limiter
    For production, use Redis-backed rate limiting
    """
    
    def __init__(self):
        # Store: {key: [timestamp1, timestamp2, ...]}
        self.requests: Dict[str, List[datetime]] = defaultdict(list)
        self.cleanup_task = None
    
    def _cleanup_old_requests(self):
        """Remove requests older than 1 hour"""
        hour_ago = datetime.now() - timedelta(hours=1)
        
        for key in list(self.requests.keys()):
            self.requests[key] = [
                ts for ts in self.requests[key]
                if ts > hour_ago
            ]
            
            # Remove empty keys
            if not self.requests[key]:
                del self.requests[key]
    
    async def check_rate_limit(
        self,
        key: str,
        limit_per_minute: int = 100,
        limit_per_hour: int = 1000
    ) -> None:
        """
        Check if request exceeds rate limits
        
        Args:
            key: Unique identifier (API key, IP address, etc.)
            limit_per_minute: Max requests per minute
            limit_per_hour: Max requests per hour
            
        Raises:
            HTTPException: If rate limit exceeded
        """
        now = datetime.now()
        minute_ago = now - timedelta(minutes=1)
        hour_ago = now - timedelta(hours=1)
        
        # Clean old requests periodically
        if len(self.requests) > 1000:  # Cleanup threshold
            self._cleanup_old_requests()
        
        # Get recent requests for this key
        recent_requests = self.requests[key]
        
        # Count requests in last minute
        requests_last_minute = sum(
            1 for ts in recent_requests if ts > minute_ago
        )
        
        # Count requests in last hour
        requests_last_hour = sum(
            1 for ts in recent_requests if ts > hour_ago
        )
        
        # Check limits
        if requests_last_minute >= limit_per_minute:
            raise HTTPException(
                status_code=429,
                detail=f"Rate limit exceeded: {limit_per_minute} requests per minute",
                headers={
                    "X-RateLimit-Limit": str(limit_per_minute),
                    "X-RateLimit-Remaining": "0",
                    "X-RateLimit-Reset": str(int((minute_ago + timedelta(minutes=1)).timestamp()))
                }
            )
        
        if requests_last_hour >= limit_per_hour:
            raise HTTPException(
                status_code=429,
                detail=f"Rate limit exceeded: {limit_per_hour} requests per hour",
                headers={
                    "X-RateLimit-Limit": str(limit_per_hour),
                    "X-RateLimit-Remaining": "0",
                    "X-RateLimit-Reset": str(int((hour_ago + timedelta(hours=1)).timestamp()))
                }
            )
        
        # Record this request
        self.requests[key].append(now)
    
    def get_remaining(self, key: str, limit_per_minute: int = 100) -> int:
        """Get remaining requests for this minute"""
        minute_ago = datetime.now() - timedelta(minutes=1)
        recent_requests = self.requests.get(key, [])
        requests_last_minute = sum(
            1 for ts in recent_requests if ts > minute_ago
        )
        return max(0, limit_per_minute - requests_last_minute)


# Global rate limiter instance
rate_limiter = RateLimiter()


async def rate_limit_dependency(request: Request):
    """
    FastAPI dependency for rate limiting
    Uses IP address as key (can be changed to API key)
    """
    # Get client IP
    client_ip = request.client.host if request.client else "unknown"
    
    # Check API key if present (higher limits for authenticated users)
    api_key = request.headers.get("X-API-Key")
    
    if api_key:
        # Authenticated users: 100 req/min, 10000 req/hour
        await rate_limiter.check_rate_limit(
            key=f"api_key:{api_key}",
            limit_per_minute=100,
            limit_per_hour=10000
        )
    else:
        # Anonymous users: 10 req/min, 100 req/hour
        await rate_limiter.check_rate_limit(
            key=f"ip:{client_ip}",
            limit_per_minute=10,
            limit_per_hour=100
        )
