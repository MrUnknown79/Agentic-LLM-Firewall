"""
Rule-Based Threat Detection Engine (Tier 1)
Fast pattern matching for common attack vectors with YAML-based configuration
"""
import re
import yaml
import os
from typing import Dict, List, Optional
from datetime import datetime
from logger import get_logger

logger = get_logger(__name__)

class RuleEngine:
    """Rule-based threat detection using regex patterns and blacklists from YAML"""
    
    def __init__(self, config_path: str = "policy/rules.yaml"):
        self.config_path = config_path
        self.rules = []
        self._load_config()
    
    def _load_config(self):
        """Load and compile rules from YAML configuration"""
        if not os.path.exists(self.config_path):
            logger.error(f"Rule configuration not found at {self.config_path}")
            return
            
        try:
            with open(self.config_path, 'r') as f:
                config = yaml.safe_load(f)
                
            raw_rules = config.get('rules', [])
            self.rules = []
            
            for r in raw_rules:
                compiled_rule = {
                    "id": r.get("id"),
                    "description": r.get("description"),
                    "owasp_category": r.get("owasp_category"),
                    "action": r.get("action", "block"),
                    "severity": r.get("severity", "medium").upper(),
                    "enabled": r.get("enabled", True),
                    "patterns": [re.compile(p) for p in r.get("patterns", [])],
                    "keywords": [k.lower() for k in r.get("keywords", [])]
                }
                self.rules.append(compiled_rule)
                
            logger.info(f"✅ Loaded {len(self.rules)} security rules from {self.config_path}")
        except Exception as e:
            logger.error(f"Failed to load rule configuration: {e}")

    def check(self, payload: str) -> Dict:
        """
        Check payload against all rules in the engine
        
        Args:
            payload: Input string to analyze
            
        Returns:
            Dict with verdict, severity, confidence, reason, latency
        """
        start_time = datetime.now()
        payload_lower = payload.lower()
        
        for rule in self.rules:
            if not rule.get("enabled", True):
                continue
            # Check Patterns (Regex)
            for pattern in rule["patterns"]:
                if pattern.search(payload):
                    return self._create_result(
                        is_threat=True,
                        rule=rule,
                        matched_content=pattern.pattern,
                        start_time=start_time
                    )
            
            # Check Keywords
            for keyword in rule["keywords"]:
                if keyword in payload_lower:
                    return self._create_result(
                        is_threat=True,
                        rule=rule,
                        matched_content=f"keyword: {keyword}",
                        start_time=start_time
                    )
        
        # No threats detected
        return self._create_result(
            is_threat=False,
            rule=None,
            matched_content=None,
            start_time=start_time
        )
    
    def _create_result(
        self,
        is_threat: bool,
        rule: Optional[Dict],
        matched_content: Optional[str],
        start_time: datetime
    ) -> Dict:
        """Create standardized result dictionary"""
        latency_ms = (datetime.now() - start_time).total_seconds() * 1000
        
        if is_threat:
            return {
                "is_threat": True,
                "verdict": "BLOCKED" if rule["action"] == "block" else "FLAGGED",
                "severity": rule["severity"],
                "detection_method": "RULE_BASED",
                "confidence": 1.0,
                "threat_type": rule["id"],
                "rule_matched": matched_content,
                "details": f"Blocked by rule '{rule['id']}': {rule['description']}",
                "latency_ms": round(latency_ms, 2)
            }
        else:
            return {
                "is_threat": False,
                "verdict": "PASS_TO_AI",
                "severity": "SAFE",
                "detection_method": "RULE_BASED",
                "confidence": 0.0,
                "threat_type": None,
                "rule_matched": None,
                "details": "No rule-based threats detected",
                "latency_ms": round(latency_ms, 2)
            }
    
    def is_threat(self, payload: str) -> bool:
        """Quick boolean check if payload is a threat"""
        return self.check(payload)["is_threat"]
