"""
Policy-based security rule engine.

Provides fast keyword and regex-based threat detection with
proper validation and professional error handling.
"""

import yaml
import re
from typing import List, Dict, Any
from logger import get_logger

logger = get_logger(__name__)


class PolicyEngine:
    """
    Rule-based policy engine for fast threat detection.
    
    Evaluates inputs against configured rules using keywords
    and regex patterns with proper validation and logging.
    """
    
    def __init__(self, rules_path: str = "policy/rules.yaml"):
        """
        Initialize policy engine with rules from YAML file.
        
        Args:
            rules_path: Path to rules configuration file
        """
        self.rules_path = rules_path
        self.max_regex_length = 500  # Prevent ReDoS attacks
        self.rules = self._load_rules()
    
    def _validate_regex_pattern(self, pattern: str) -> bool:
        """
        Validate regex pattern to prevent ReDoS attacks.
        
        Args:
            pattern: Regex pattern to validate
            
        Returns:
            True if pattern is safe, False otherwise
        """
        if len(pattern) > self.max_regex_length:
            logger.warning(f"Regex pattern too long: {len(pattern)} chars")
            return False
        
        # Check for potentially dangerous patterns
        dangerous_patterns = [
            r'\(\?\=',  # Lookahead
            r'\(\?\!',  # Negative lookahead
            r'\(\?\<\=',  # Lookbehind
            r'\(\?\<\!',  # Negative lookbehind
            r'\*\+',  # Nested quantifiers
            r'\+\*',  # Nested quantifiers
        ]
        
        for dangerous in dangerous_patterns:
            if re.search(dangerous, pattern):
                logger.warning(f"Potentially dangerous regex pattern detected: {pattern}")
                return False
        
        return True
    
    def _load_rules(self) -> List[Dict[str, Any]]:
        """
        Load and validate rules from YAML file.
        
        Returns:
            List of validated rule dictionaries
        """
        try:
            with open(self.rules_path, 'r') as f:
                data = yaml.safe_load(f)
                
                if not isinstance(data, dict):
                    logger.error("Invalid rules file format: expected dictionary")
                    return []
                
                rules = data.get('rules', [])
                
                if not isinstance(rules, list):
                    logger.error("Invalid rules format: expected list")
                    return []
                
                # Validate each rule
                validated_rules = []
                for idx, rule in enumerate(rules):
                    if not isinstance(rule, dict):
                        logger.warning(f"Skipping invalid rule at index {idx}")
                        continue
                    
                    # Validate required fields
                    if 'action' not in rule or 'description' not in rule:
                        logger.warning(f"Skipping rule at index {idx}: missing required fields")
                        continue
                    
                    if rule['action'] not in ('block', 'flag'):
                        logger.warning(f"Skipping rule at index {idx}: invalid action")
                        continue
                    
                    # Validate regex patterns
                    if 'patterns' in rule:
                        valid_patterns = []
                        for pattern in rule['patterns']:
                            if self._validate_regex_pattern(pattern):
                                try:
                                    re.compile(pattern)
                                    valid_patterns.append(pattern)
                                except re.error as e:
                                    logger.warning(f"Invalid regex pattern: {pattern} - {e}")
                            else:
                                logger.warning(f"Skipping dangerous pattern: {pattern}")
                        
                        rule['patterns'] = valid_patterns
                    
                    validated_rules.append(rule)
                
                logger.info(f"Loaded {len(validated_rules)} valid rules from {self.rules_path}")
                return validated_rules
        
        except FileNotFoundError:
            logger.error(f"Rules file not found: {self.rules_path}")
            return []
        except yaml.YAMLError as e:
            logger.error(f"YAML parsing error in {self.rules_path}: {e}")
            return []
        except Exception as e:
            logger.error(f"Error loading rules: {e}")
            return []
    
    def evaluate(self, text: str) -> Dict[str, Any]:
        """
        Evaluate text against policy rules.
        
        Args:
            text: Input text to evaluate
            
        Returns:
            Dictionary containing:
                - allowed: Boolean indicating if input is allowed
                - flags: List of flagged issues
                - blocked_reasons: List of reasons for blocking
        """
        verdict = {
            "allowed": True,
            "flags": [],
            "blocked_reasons": []
        }
        
        if not isinstance(text, str):
            logger.warning("Non-string input provided to policy engine")
            text = str(text)
        
        text_lower = text.lower()
        
        for rule in self.rules:
            matched = False
            
            # Check keywords
            if 'keywords' in rule and isinstance(rule['keywords'], list):
                for keyword in rule['keywords']:
                    if not isinstance(keyword, str):
                        continue
                    
                    if keyword.lower() in text_lower:
                        matched = True
                        logger.debug(f"Keyword match: '{keyword}' in rule '{rule['description']}'")
                        break
            
            # Check regex patterns
            if 'patterns' in rule and isinstance(rule['patterns'], list) and not matched:
                for pattern in rule['patterns']:
                    try:
                        if re.search(pattern, text, re.IGNORECASE):
                            matched = True
                            logger.debug(f"Pattern match: '{pattern}' in rule '{rule['description']}'")
                            break
                    except re.error as e:
                        logger.error(f"Regex error with pattern '{pattern}': {e}")
                        continue
            
            # Apply rule action
            if matched:
                if rule['action'] == 'block':
                    verdict['allowed'] = False
                    verdict['blocked_reasons'].append(rule['description'])
                    logger.info(f"Input blocked by rule: {rule['description']}")
                elif rule['action'] == 'flag':
                    verdict['flags'].append(rule['description'])
                    logger.info(f"Input flagged by rule: {rule['description']}")
        
        return verdict
