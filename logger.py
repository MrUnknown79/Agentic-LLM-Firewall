"""
Professional logging configuration for the firewall system.

Provides structured, consistent logging across all modules without
emojis or casual language. Supports multiple log levels and formats.
"""

import logging
import sys
from typing import Optional
from logging.handlers import RotatingFileHandler
import os


class FirewallLogger:
    """
    Centralized logging configuration for the firewall application.
    
    Provides consistent, professional logging across all modules with
    proper formatting, rotation, and level management.
    """
    
    _instance: Optional['FirewallLogger'] = None
    _initialized: bool = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self._setup_logging()
            FirewallLogger._initialized = True
    
    def _setup_logging(self) -> None:
        """Configure logging with professional formatting and handlers."""
        if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
            try:
                sys.stdout.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
        # Create logs directory if it doesn't exist
        log_dir = "logs"
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # Configure root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.INFO)
        
        # Remove existing handlers
        root_logger.handlers.clear()
        
        # Console handler with professional format
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_format = logging.Formatter(
            '[%(asctime)s] %(levelname)-8s [%(name)s] %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(console_format)
        
        # File handler with rotation
        file_handler = RotatingFileHandler(
            os.path.join(log_dir, 'firewall.log'),
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5,
            encoding="utf-8"
        )
        file_handler.setLevel(logging.DEBUG)
        file_format = logging.Formatter(
            '[%(asctime)s] %(levelname)-8s [%(name)s:%(lineno)d] %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_format)
        
        # Add handlers
        root_logger.addHandler(console_handler)
        root_logger.addHandler(file_handler)
    
    @staticmethod
    def get_logger(name: str) -> logging.Logger:
        """
        Get a logger instance for the specified module.
        
        Args:
            name: Module name (typically __name__)
            
        Returns:
            Configured logger instance
        """
        return logging.getLogger(name)


def get_logger(name: str) -> logging.Logger:
    """
    Convenience function to get a logger instance.
    
    Args:
        name: Module name (typically __name__)
        
    Returns:
        Configured logger instance
    """
    FirewallLogger()  # Ensure logging is initialized
    return logging.getLogger(name)
