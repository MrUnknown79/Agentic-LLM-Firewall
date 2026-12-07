import time
import secrets
import bcrypt
import os
from datetime import datetime, timedelta
from typing import Optional
from fastapi import HTTPException, status, Header
from jose import jwt, JWTError
from core.database import db_manager
from logger import get_logger

logger = get_logger(__name__)

# JWT Configuration (never use a static hardcoded fallback)
JWT_SECRET = os.getenv("JWT_SECRET") or os.getenv("SECRET_KEY")
if not JWT_SECRET:
    JWT_SECRET = secrets.token_hex(32)
    logger.warning("JWT_SECRET/SECRET_KEY not set; using ephemeral per-process secret")
JWT_ALGORITHM = "HS256"
TOKEN_EXPIRY_MINUTES = 60 * 24 * 7 # 7 days

def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt with cost factor 12.
    
    Args:
        password: Plain text password
        
    Returns:
        Hashed password string
    """
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password_hash(plain_password: str, stored_hash: str) -> bool:
    """
    Verify a password against a stored bcrypt hash.
    
    Args:
        plain_password: Plain text password to verify
        stored_hash: Stored bcrypt hash
        
    Returns:
        True if password matches, False otherwise
    """
    try:
        return bcrypt.checkpw(
            plain_password.encode('utf-8'),
            stored_hash.encode('utf-8')
        )
    except Exception as e:
        logger.error(f"Password verification error: {e}")
        return False

def generate_api_key() -> str:
    """Generate a persistent API key in the format sk_live_[32 chars]"""
    return f"sk_live_{secrets.token_hex(16)}"

def authenticate_user(email: str, password: str) -> Optional[str]:
    """Authenticate user and return session token if successful."""
    user = db_manager.get_user(email)
    if not user:
        return None
        
    stored_email, stored_hash, stored_key = user
    if verify_password_hash(password, stored_hash):
        # Create JWT token
        expire = datetime.utcnow() + timedelta(minutes=TOKEN_EXPIRY_MINUTES)
        to_encode = {"sub": email, "exp": expire}
        token = jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)
        
        # Ensure user has a persistent API key for n8n
        if not stored_key:
            new_key = generate_api_key()
            db_manager.update_user_api_key(email, new_key)
            
        return token
    return None

def register_user(email: str, password: str) -> None:
    """
    Register a new user with strong password requirements.
    
    Args:
        email: User email address
        password: User password (min 12 characters)
        
    Raises:
        ValueError: If email or password validation fails
    """
    # Email validation
    if "@" not in email or "." not in email.split("@")[1]:
        raise ValueError("Invalid email format")
    
    # Password strength validation (min 12 chars)
    if len(password) < 12:
        raise ValueError("Password must be at least 12 characters")
    
    # Check password complexity
    import re
    if not re.search(r'[A-Z]', password):
        raise ValueError("Password must contain at least one uppercase letter")
    if not re.search(r'[a-z]', password):
        raise ValueError("Password must contain at least one lowercase letter")
    if not re.search(r'\d', password):
        raise ValueError("Password must contain at least one digit")
    
    # Hash and store
    hashed = hash_password(password)
    api_key = generate_api_key()
    db_manager.create_user(email, hashed, api_key)

def verify_token(token: str) -> bool:
    """Verify if a JWT token is valid and not expired."""
    if not token:
        return False
        
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        email = payload.get("sub")
        return bool(email)
    except JWTError:
        return False

async def get_current_user(
    x_api_token: Optional[str] = Header(None),
    x_api_key: Optional[str] = Header(None),
    authorization: Optional[str] = Header(None)
):
    """
    Unified Identity Dependency:
    1. Authorization: Bearer <JWT> (Clerk/Google Identity)
    2. X-API-Key: <Secret> (n8n/Persistent Integration)
    3. X-API-Token: <Session> (Legacy Dashboard Login)
    """
    # 1. Clerk / OAuth (Priority)
    if authorization and authorization.startswith("Bearer "):
        from core.clerk_auth import verify_clerk_token
        from fastapi.security import HTTPAuthorizationCredentials
        try:
            creds = HTTPAuthorizationCredentials(scheme="Bearer", credentials=authorization.split(" ")[1])
            user_info = await verify_clerk_token(creds)
            # We return a dict for Clerk users so the caller can access name/picture
            return user_info
        except Exception as e:
            logger.debug(f"Clerk verification failed: {e}")
            pass

    # 2. Check Session Token (Dashboard) via JWT
    if x_api_token:
        try:
            payload = jwt.decode(x_api_token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
            email = payload.get("sub")
            if email:
                return email
        except JWTError:
            pass
        
    # 3. Check Persistent API Key (External)
    if x_api_key:
        email = db_manager.get_user_by_api_key(x_api_key)
        if email:
            return email
        
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Valid Identity (Clerk JWT), Session, or API Key required"
    )
