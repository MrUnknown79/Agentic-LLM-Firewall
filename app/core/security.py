"""
Security utilities for input validation and sanitization
"""
from pydantic import BaseModel, field_validator, Field, StringConstraints
from typing import Optional, Dict, Annotated
import re


class AnalyzeRequest(BaseModel):
    """Request model for /api/v1/analyze endpoint"""
    
    payload: Annotated[str, StringConstraints(min_length=1, max_length=10000)] = Field(
        ...,
        description="Input text to analyze for threats"
    )
    
    source_ip: Optional[str] = Field(
        None,
        description="Source IP address (optional)"
    )
    
    context: Optional[Dict] = Field(
        None,
        description="Additional context (URL, method, headers, etc.)"
    )
    
    @field_validator('payload')
    @classmethod
    def sanitize_payload(cls, v: str) -> str:
        """Sanitize payload input"""
        # Remove null bytes
        v = v.replace('\x00', '')
        
        # Check for excessive special characters (potential attack)
        special_chars = len(re.findall(r'[<>{}()\[\]\\]', v))
        if special_chars > 100:
            raise ValueError("Too many special characters in payload")
        
        return v.strip()
    
    @field_validator('source_ip')
    @classmethod
    def validate_ip(cls, v: Optional[str]) -> Optional[str]:
        """Validate IP address format"""
        if v is None:
            return v
        
        # Simple IP validation (IPv4)
        ip_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
        if not re.match(ip_pattern, v):
            raise ValueError("Invalid IP address format")
        
        # Check each octet is 0-255
        octets = v.split('.')
        if any(int(octet) > 255 for octet in octets):
            raise ValueError("Invalid IP address range")
        
        return v


class LoginRequest(BaseModel):
    """Request model for login"""
    
    email: Annotated[str, StringConstraints(min_length=3, max_length=255)] = Field(
        ...,
        description="User email address"
    )
    
    password: Annotated[str, StringConstraints(min_length=8, max_length=128)] = Field(
        ...,
        description="User password"
    )
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v: str) -> str:
        """Basic email validation"""
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, v):
            raise ValueError("Invalid email format")
        return v.lower()


class RegisterRequest(BaseModel):
    """Request model for registration"""
    
    email: Annotated[str, StringConstraints(min_length=3, max_length=255)] = Field(
        ...,
        description="User email address"
    )
    
    password: Annotated[str, StringConstraints(min_length=12, max_length=128)] = Field(
        ...,
        description="User password (min 12 characters)"
    )
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v: str) -> str:
        """Basic email validation"""
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, v):
            raise ValueError("Invalid email format")
        return v.lower()
    
    @field_validator('password')
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        """Enforce password strength requirements"""
        if len(v) < 12:
            raise ValueError("Password must be at least 12 characters")
        
        # Check for at least one uppercase, lowercase, digit
        if not re.search(r'[A-Z]', v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r'[a-z]', v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not re.search(r'\d', v):
            raise ValueError("Password must contain at least one digit")
        
        return v


def sanitize_sql_input(value: str) -> str:
    """
    Sanitize input to prevent SQL injection
    Note: This is a backup - always use parameterized queries!
    """
    # Remove common SQL injection characters
    dangerous_chars = ["'", '"', ';', '--', '/*', '*/', 'xp_', 'sp_']
    
    for char in dangerous_chars:
        value = value.replace(char, '')
    
    return value


def validate_api_key_format(api_key: str) -> bool:
    """Validate API key format"""
    # API keys should be: sk_live_ or sk_test_ followed by 32 alphanumeric chars
    pattern = r'^sk_(live|test)_[a-zA-Z0-9]{32}$'
    return bool(re.match(pattern, api_key))
