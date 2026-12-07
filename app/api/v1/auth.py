"""
Authentication endpoints
"""
from fastapi import APIRouter, HTTPException, status, Depends
from app.core.security import LoginRequest, RegisterRequest
from core.auth import authenticate_user, register_user, get_current_user, generate_api_key
from core.database import db_manager
from logger import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.post("/register")
async def register(request: RegisterRequest):
    """
    Register a new user
    
    **Requirements:**
    - Email: valid format
    - Password: min 12 chars, uppercase, lowercase, digit
    
    **Returns:**
    - message: success message
    - email: registered email
    """
    try:
        register_user(request.email, request.password)
        logger.info(f"New user registered: {request.email}")
        
        return {
            "message": "User registered successfully",
            "email": request.email
        }
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Registration failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed. Please try again."
        )


@router.post("/login")
async def login(request: LoginRequest):
    """
    Authenticate user and receive token
    
    **Returns:**
    - token: authentication token (valid 24 hours)
    - email: user email
    """
    try:
        token = authenticate_user(request.email, request.password)
        
        if not token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        logger.info(f"User logged in: {request.email}")
        
        return {
            "token": token,
            "email": request.email,
            "expires_in": 86400  # 24 hours in seconds
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed. Please try again."
        )

@router.get("/me")
async def get_me(current_user: any = Depends(get_current_user)):
    """
    Get current user profile and persistent API Key (Hybrid Identity)
    """
    try:
        # Case A: Clerk User (dict)
        if isinstance(current_user, dict):
            return {
                "email": current_user.get("email"),
                "name": current_user.get("name"),
                "picture": current_user.get("picture"),
                "api_key": "CLERK_MANAGED",
                "role": "admin",
                "is_clerk": True
            }
            
        # Case B: Legacy User (str email)
        user_data = db_manager.get_user(current_user)
        if not user_data:
            raise HTTPException(status_code=404, detail="User not found")
            
        email, p_hash, api_key = user_data
        return {
            "email": email,
            "api_key": api_key,
            "name": email.split("@")[0].capitalize(),
            "picture": f"https://ui-avatars.com/api/?name={email}",
            "role": "admin",
            "is_clerk": False
        }
    except Exception as e:
        logger.error(f"Failed to fetch user data: {e}")
        raise HTTPException(status_code=500, detail="Internal error")

@router.get("/setup-status")
async def get_setup_status():
    """Check if the system has been initialized with at least one user"""
    try:
        has_users = db_manager.has_users()
        return {"initialized": has_users}
    except Exception as e:
        logger.error(f"Failed to check setup status: {e}")
        return {"initialized": False}

@router.get("/verify-token")
async def verify_token_endpoint(token: str):
    """Verify if a session token is valid"""
    from core.auth import verify_token
    is_valid = verify_token(token)
    return {"valid": is_valid}


@router.post("/regenerate-key")
async def regenerate_api_key(current_user: any = Depends(get_current_user)):
    """Generate a new persistent API key for the authenticated user."""
    email = current_user.get("email") if isinstance(current_user, dict) else current_user
    if not email:
        raise HTTPException(status_code=400, detail="Unable to resolve user identity")
    new_key = generate_api_key()
    db_manager.update_user_api_key(email, new_key)
    logger.info(f"API key regenerated for {email}")
    return {"status": "success", "api_key": new_key}


@router.post("/revoke-key")
async def revoke_api_key(current_user: any = Depends(get_current_user)):
    """Revoke the authenticated user's persistent API key."""
    email = current_user.get("email") if isinstance(current_user, dict) else current_user
    if not email:
        raise HTTPException(status_code=400, detail="Unable to resolve user identity")
    db_manager.update_user_api_key(email, None)
    logger.info(f"API key revoked for {email}")
    return {"status": "success", "api_key": None}
