"""
Risk analysis engine combining policy rules and LLM evaluation.

Provides multi-layered threat detection with proper error handling,
input validation, and professional logging.
"""

from typing import Dict
from policy.engine import PolicyEngine
from risk_engine.llm_judge import LLMJudge
from logger import get_logger
from config import config

logger = get_logger(__name__)


class RiskAnalyzer:
    """
    Multi-layered security risk analyzer.
    
    Combines fast policy-based filtering with deep LLM analysis
    for comprehensive threat detection.
    """
    
    def __init__(self):
        """Initialize risk analyzer with policy engine and LLM judge."""
        try:
            self.policy_engine = PolicyEngine()
            if config.llm.enabled:
                self.llm_judge = LLMJudge()
                logger.info("Risk analyzer initialized successfully (AI Enabled)")
            else:
                self.llm_judge = None
                logger.info("Risk analyzer initialized successfully (AI Disabled - Safe Mode)")
        except Exception as e:
            logger.error(f"Failed to initialize risk analyzer: {e}")
            raise
    
    def _validate_input(self, text: str) -> None:
        """
        Validate input text.
        
        Args:
            text: Input text to validate
            
        Raises:
            ValueError: If input is invalid
        """
        if not isinstance(text, str):
            raise ValueError("Input must be a string")
        
        if not text or not text.strip():
            raise ValueError("Input cannot be empty")
        
        if len(text) > config.security.max_input_length:
            raise ValueError(
                f"Input exceeds maximum length of {config.security.max_input_length} characters"
            )
    
    def _calculate_risk_score(
        self,
        policy_result: Dict,
        llm_result: Dict
    ) -> float:
        """
        Calculate overall risk score from policy and LLM results.
        
        Args:
            policy_result: Policy engine evaluation result
            llm_result: LLM judge evaluation result
            
        Returns:
            Risk score between 0.0 and 1.0
        """
        # Start with LLM risk score if available
        llm_risk = llm_result.get('risk_score', 0.0)
        
        # Increase risk if policy flagged issues
        policy_risk = 0.5 if policy_result.get('flags') else 0.0
        
        # Use maximum of both scores
        risk_score = max(llm_risk, policy_risk)
        
        # Ensure score is in valid range
        return max(0.0, min(1.0, risk_score))
    
    async def analyze(self, text: str) -> Dict:
        """
        Analyze input text for security threats.
        
        Performs two-layer analysis:
        1. Fast policy-based keyword/regex matching
        2. Deep LLM-based semantic analysis
        
        Args:
            text: Input text to analyze
            
        Returns:
            Dictionary containing:
                - risk_score: Float between 0.0 and 1.0
                - verdict: 'BLOCK', 'WARN', or 'ALLOW'
                - policy_details: Policy engine results
                
        Raises:
            ValueError: If input validation fails
        """
        try:
            # Validate input
            self._validate_input(text)
            
            # Layer 1: Policy Engine (Fast RegEx/Keyword)
            logger.debug("Running policy engine evaluation")
            policy_result = self.policy_engine.evaluate(text)
            
            if not policy_result['allowed']:
                logger.info(f"Request blocked by policy: {policy_result['blocked_reasons']}")
                return {
                    "risk_score": 1.0,
                    "verdict": "BLOCK",
                    "policy_details": policy_result
                }
            
            # Layer 2: LLM Judge (Deep Analysis)
            if config.llm.enabled and self.llm_judge:
                logger.debug("Running LLM evaluation")
                llm_result = await self.llm_judge.evaluate(text)
                
                # Check LLM verdict
                if llm_result.get("is_safe") is False:
                    risk_score = float(llm_result.get("risk_score", 1.0))
                    reason = llm_result.get('reason', 'Potential security threat detected')
                    blocked_reasons.append(f"LLM Analysis: {reason}")
                    policy_result['allowed'] = False
                    policy_result['blocked_reasons'].extend(blocked_reasons)
                    logger.info(f"Request blocked by LLM: {reason}")
            else:
                 # AI Disabled Fallback
                 llm_result = {"risk_score": 0.0, "is_safe": True}
                 logger.debug("LLM evaluation skipped (Disabled)")
            
            # Calculate final risk score
            final_risk_score = self._calculate_risk_score(policy_result, llm_result)
            
            # Determine verdict
            if not policy_result['allowed']:
                verdict = "BLOCK"
            elif final_risk_score > 0.5:
                verdict = "WARN"
            else:
                verdict = "ALLOW"
            
            logger.info(f"Analysis complete: verdict={verdict}, risk_score={final_risk_score:.2f}")
            
            return {
                "risk_score": final_risk_score,
                "verdict": verdict,
                "policy_details": policy_result
            }
        
        except ValueError as e:
            logger.error(f"Input validation error: {e}")
            raise
        except Exception as e:
            logger.error(f"Analysis error: {e}")
            # Return safe default on error
            return {
                "risk_score": 0.5,
                "verdict": "WARN",
                "policy_details": {
                    "allowed": True,
                    "flags": ["Analysis error occurred"],
                    "blocked_reasons": []
                }
            }

    def check_health(self) -> Dict:
        """
        Check health of all analysis components.
        
        Returns:
            Dict containing status of individual components
        """
        llm_health = self.llm_judge.check_health() if self.llm_judge else {"status": "disabled"}
        
        return {
            "status": "operational" if llm_health["status"] in ("operational", "disabled") else "degraded",
            "llm": llm_health,
            "policy_engine": "operational" # Always operational if class exists
        }
