"""
Configuration management for the firewall system.

Provides centralized, type-safe configuration with validation
and environment variable support.
"""

import os
from typing import Optional, List
from dataclasses import dataclass, field


@dataclass
class DatabaseConfig:
    """Database configuration settings."""
    name: str = "firewall.db"
    timeout: float = 5.0
    check_same_thread: bool = False
    
    def validate(self) -> None:
        """Validate database configuration."""
        if not self.name:
            raise ValueError("Database name cannot be empty")
        if self.timeout <= 0:
            raise ValueError("Database timeout must be positive")


@dataclass
class APIConfig:
    """API server configuration settings."""
    host: str = "0.0.0.0"
    port: int = 8000
    max_request_size: int = 1048576  # 1MB
    rate_limit_requests: int = 100
    rate_limit_window: int = 60  # seconds
    allowed_origins: List[str] = field(
        default_factory=lambda: [
            o.strip()
            for o in os.getenv("ALLOWED_ORIGINS", "http://localhost:8000,http://127.0.0.1:8000").split(",")
            if o.strip()
        ]
    )
    
    def validate(self) -> None:
        """Validate API configuration."""
        if not 1 <= self.port <= 65535:
            raise ValueError("Port must be between 1 and 65535")
        if self.max_request_size <= 0:
            raise ValueError("Max request size must be positive")
        if self.rate_limit_requests <= 0:
            raise ValueError("Rate limit requests must be positive")


@dataclass
class SecurityConfig:
    """Security-related configuration settings."""
    max_input_length: int = 10000
    max_payload_display: int = 200
    alert_id_pattern: str = r'^SGNL-[A-F0-9]{6}$'
    allowed_severities: tuple = ('CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'SAFE')
    dashboard_password: str = field(default_factory=lambda: os.getenv("DASHBOARD_PASSWORD", ""))
    
    def validate(self) -> None:
        """Validate security configuration."""
        if self.max_input_length <= 0:
            raise ValueError("Max input length must be positive")
        if self.max_payload_display <= 0:
            raise ValueError("Max payload display must be positive")


@dataclass
class LLMConfig:
    """LLM model configuration settings."""
    enabled: bool = True  # Restored after plan approval
    model_repo: str = "bartowski/Phi-3.5-mini-instruct-GGUF"
    model_file: str = "Phi-3.5-mini-instruct-Q4_K_M.gguf"
    context_length: int = 512
    num_threads: int = 4
    max_tokens: int = 256
    temperature: float = 0.1
    fine_tuned_dir: str = "fine_tuned_weights"
    
    def validate(self) -> None:
        """Validate LLM configuration."""
        if self.context_length <= 0:
            raise ValueError("Context length must be positive")
        if self.num_threads <= 0:
            raise ValueError("Number of threads must be positive")
        if self.max_tokens <= 0:
            raise ValueError("Max tokens must be positive")
        if not 0 <= self.temperature <= 2:
            raise ValueError("Temperature must be between 0 and 2")


@dataclass
class ConnectorsConfig:
    """External connector configuration settings."""
    n8n_url: Optional[str] = None
    
    def validate(self) -> None:
        """Validate connectors configuration."""
        pass


class Config:
    """
    Main configuration class for the firewall system.
    
    Provides centralized access to all configuration settings with
    validation and environment variable support.
    """
    
    def __init__(self):
        """Initialize configuration from environment variables and defaults."""
        self.database = DatabaseConfig(
            name=os.getenv('DB_NAME', 'firewall.db'),
            timeout=float(os.getenv('DB_TIMEOUT', '5.0'))
        )
        
        self.api = APIConfig(
            host=os.getenv('API_HOST', '0.0.0.0'),
            port=int(os.getenv('API_PORT', '8000')),
            max_request_size=int(os.getenv('MAX_REQUEST_SIZE', '1048576'))
        )
        
        self.security = SecurityConfig(
            max_input_length=int(os.getenv('MAX_INPUT_LENGTH', '10000'))
        )
        
        self.llm = LLMConfig(
            enabled=os.getenv('LLM_ENABLED', 'True').lower() == 'true',
            num_threads=int(os.getenv('LLM_THREADS', '1'))
        )
        
        self.connectors = ConnectorsConfig(
            n8n_url=os.getenv('N8N_URL', 'http://localhost:5678')
        )
        
        # Validate all configurations
        self.validate()
    
    def validate(self) -> None:
        """Validate all configuration sections."""
        self.database.validate()
        self.api.validate()
        self.security.validate()
        self.llm.validate()
        self.connectors.validate()


# Global configuration instance
config = Config()
