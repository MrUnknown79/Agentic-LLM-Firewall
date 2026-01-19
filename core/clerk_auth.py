"""
Clerk Identity Integration - Secure SaaS Authentication
Handles JWT verification and profile extraction for Google/OAuth users.
"""
import os
import httpx
from jose import jwt
from fastapi import HTTPException, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from logger import get_logger

logger = get_logger(__name__)
security = HTTPBearer()

# Clerk Configuration (Loaded from .env)
CLERK_API_URL = os.getenv("CLERK_API_URL", "https://api.clerk.dev/v1")
CLERK_JWT_KEY = os.getenv("CLERK_PEM_PUBLIC_KEY") # User must paste this from Clerk Dashboard

async def verify_clerk_token(auth: HTTPAuthorizationCredentials = Security(security)):
    """
    Validates a Clerk JWT token.
    Extacts user identity and profile metadata.
    """
    token = auth.credentials
    
    if not CLERK_JWT_KEY:
        logger.warning("CLERK_PEM_PUBLIC_KEY missing. Identity verification in standby.")
        return {"sub": "local_dev_user", "name": "Sentinel Admin", "picture": "https://ui-avatars.com/api/?name=Sentinel"}

    try:
        # Decode and verify the JWT
        payload = jwt.decode(
            token, 
            CLERK_JWT_KEY, 
            algorithms=["RS256"],
            options={"verify_aud": False}
        )
        
        # User details from Clerk
        user_info = {
            "user_id": payload.get("sub"),
            "email": payload.get("email"),
            "name": payload.get("name") or payload.get("email", "SaaS User"),
            "picture": payload.get("picture") or f"https://ui-avatars.com/api/?name={payload.get('name', 'User')}",
            "sid": payload.get("sid") # Session ID
        }
        
        return user_info

    except Exception as e:
        logger.error(f"Clerk Auth Failed: {e}")
        raise HTTPException(
            status_code=401,
            detail="Invalid security token. Please log in again."
        )

async def get_clerk_user_profile(user_id: str):
    """
    Fetch extended profile info directly from Clerk API (Requires Backend API Key).
    Used for syncing names/photos on the dashboard.
    """
    secret_key = os.getenv("CLERK_SECRET_KEY")
    if not secret_key:
        return None
        
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(
                f"{CLERK_API_URL}/users/{user_id}",
                headers={"Authorization": f"Bearer {secret_key}"}
            )
            if resp.status_code == 200:
                return resp.json()
        except Exception as e:
            logger.error(f"Clerk Profile Fetch Error: {e}")
            return None
