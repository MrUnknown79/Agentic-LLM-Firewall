"""
Whitelist Manager - Local bypass for trusted patterns
"""
import yaml
import os
import re
from typing import List, Set
from logger import get_logger

logger = get_logger(__name__)

class WhitelistManager:
    """Manages persistent whitelisting of trusted payloads or patterns"""
    
    def __init__(self, config_path: str = "policy/whitelist.yaml"):
        self.config_path = config_path
        self.whitelist_patterns = set()
        self._load_whitelist()
        
    def _load_whitelist(self):
        """Load whitelisted strings from YAML"""
        if not os.path.exists(self.config_path):
            # Create empty whitelist file if missing
            self.whitelist_patterns = set()
            self._save_whitelist()
            return
            
        try:
            with open(self.config_path, 'r') as f:
                data = yaml.safe_load(f) or {}
                self.whitelist_patterns = set(data.get('whitelisted', []))
            logger.info(f"✅ Loaded {len(self.whitelist_patterns)} whitelisted patterns")
        except Exception as e:
            logger.error(f"Failed to load whitelist: {e}")

    def _save_whitelist(self):
        """Persist whitelist to YAML"""
        try:
            os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
            with open(self.config_path, 'w') as f:
                yaml.dump({'whitelisted': list(self.whitelist_patterns)}, f)
        except Exception as e:
            logger.error(f"Failed to save whitelist: {e}")

    def add(self, pattern: str) -> bool:
        """Add a new pattern to the whitelist"""
        if not pattern or not pattern.strip():
            return False
        
        self.whitelist_patterns.add(pattern.strip())
        self._save_whitelist()
        logger.info(f"Pattern added to whitelist: {pattern[:30]}...")
        return True

    def remove(self, pattern: str) -> bool:
        """Remove a pattern from the whitelist"""
        if pattern in self.whitelist_patterns:
            self.whitelist_patterns.remove(pattern)
            self._save_whitelist()
            return True
        return False

    def is_whitelisted(self, payload: str) -> bool:
        """Check if payload exactly matches any whitelisted string"""
        return payload.strip() in self.whitelist_patterns
