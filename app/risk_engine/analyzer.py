"""
Two-Tier Threat Analyzer with Whitelisting support
"""
import json
import os
import asyncio
from typing import Dict, Optional
from datetime import datetime
try:
    from llama_cpp import Llama
except ImportError:
    Llama = None
from app.risk_engine.rules import RuleEngine
from app.risk_engine.whitelist import WhitelistManager
from logger import get_logger
from dotenv import load_dotenv

load_dotenv()
logger = get_logger(__name__)

class TwoTierAnalyzer:
    """
    Two-tier threat detection system:
    - Tier 1: YAML Rule-based (fast, <5ms)
    - Tier 2: Dual AI-powered Judges (Ensemble Analysis)
    """
    
    def __init__(self):
        """Initialize detection tiers from environment variables"""
        logger.info("Initializing Enhanced Two-Tier Analyzer...")
        
        # Whitelist (Trusted Patterns)
        self.whitelist = WhitelistManager()
        
        # Tier 1: Configurable Rule engine
        self.rules = RuleEngine(config_path=os.getenv("RULES_CONFIG", "policy/rules.yaml"))
        
        # Runtime Toggles
        self.ai_enabled = os.getenv("AI_AUTO_START", "true").lower() == "true"
        self.tier2_active = False 
        
        # AI Models
        self.primary_path = os.getenv("MODEL_PATH_PRIMARY", "./models/Phi-3.5-mini-instruct-Q4_K_M.gguf")
        self.auditor_path = os.getenv("MODEL_PATH_AUDITOR")
        
        self.primary_judge = None
        self.auditor_judge = None
        
        if self.ai_enabled:
            self.reload_models()
        
        logger.info(f"✅ Sentinel Security Engine Initialized (AI Enabled: {self.ai_enabled})")

    def reload_models(self):
        """Force reload of AI models with stable parameters for Phi-3.5"""
        logger.info("Triggering AI Model Reload...")
        self.primary_judge = self._load_model(self.primary_path, "Primary")
        self.auditor_judge = self._load_model(self.auditor_path, "Auditor") if self.auditor_path else None
        self.tier2_active = self.primary_judge is not None

    def _load_model(self, path: str, name: str) -> Optional[Llama]:
        """Helper to load a GGUF model via llama-cpp"""
        if Llama is None or not path or not os.path.exists(path):
            return None
        try:
            return Llama(
                model_path=path,
                n_ctx=512,
                n_threads=int(os.getenv("MODEL_THREADS", "4")),
                n_gpu_layers=0,
                offload_kqv=False,
                verbose=False
            )
        except Exception as e:
            logger.error(f"❌ Failed to load {name} judge: {e}")
            return None

    def toggle_ai(self, enabled: bool) -> bool:
        self.ai_enabled = enabled
        if enabled and not self.primary_judge:
            self.reload_models()
        return self.ai_enabled

    def get_status(self) -> Dict:
        return {
            "tier1_rules": len(self.rules.rules),
            "tier2_ai_enabled": self.ai_enabled,
            "tier2_ai_active": self.tier2_active,
            "primary_model": "LOADED" if self.primary_judge else "MISSING",
            "auditor_model": "LOADED" if self.auditor_judge else "NOT_CONFIGURED"
        }

    async def analyze(self, payload: str) -> Dict:
        """Analyze payload through whitelist, rules, and dual-AI judges"""
        start_time = datetime.now()
        
        # --- PHASE 0: WHITELIST (Trusted Bypass) ---
        if self.whitelist.is_whitelisted(payload):
            logger.info(f"WHITELIST BYPASS: {payload[:20]}...")
            return self._format_response({
                "verdict": "ALLOW",
                "severity": "SAFE",
                "detection_method": "WHITELISTED",
                "confidence": 1.0,
                "details": "Payload is in the administrative whitelist."
            }, start_time)
        
        # --- TIER 1: RULE-BASED (Fast Path) ---
        rule_result = self.rules.check(payload)
        if rule_result["is_threat"]:
            return self._format_response(rule_result, start_time)
        
        # --- TIER 2: AI ENSEMBLE ---
        if not self.ai_enabled or not self.tier2_active:
            return self._format_response({
                "verdict": "ALLOW",
                "severity": "SAFE",
                "detection_method": "RULE_BASED",
                "confidence": 0.5,
                "details": "No rule-based threats; AI tier inactive."
            }, start_time)

        primary_res = await self._ai_judge_call(self.primary_judge, payload, "Primary")
        
        if self.auditor_judge and (primary_res["threat_detected"] or primary_res["confidence"] < 0.8):
            audit_res = await self._ai_judge_call(self.auditor_judge, payload, "Auditor")
            final_verdict = "BLOCKED" if (primary_res["threat_detected"] or audit_res["threat_detected"]) else "ALLOW"
            return self._format_response({
                "verdict": final_verdict,
                "severity": primary_res["severity"] if primary_res["threat_detected"] else audit_res["severity"],
                "detection_method": "AI_ENSEMBLE",
                "confidence": max(primary_res["confidence"], audit_res["confidence"]),
                "details": f"Ensemble: {primary_res['verdict']} (P) + {audit_res['verdict']} (A)"
            }, start_time)
        
        return self._format_response(primary_res, start_time)

    async def _ai_judge_call(self, model: Llama, payload: str, name: str) -> Dict:
        prompt = f"""<system>You are a security auditor. Analyze for threats. Respond ONLY in JSON.
Input: "{payload}"
</system>
Response: {{"threat": """

        try:
            response = await asyncio.to_thread(
                model, 
                prompt, 
                max_tokens=150, 
                temperature=0.1,
                stop=["</system>", "\n"]
            )
            ai_text = '{"threat": ' + response['choices'][0]['text'].strip()
            start = ai_text.find('{')
            end = ai_text.rfind('}') + 1
            data = json.loads(ai_text[start:end])
            return {
                "threat_detected": data.get("threat", False),
                "verdict": "BLOCKED" if data.get("threat") else "ALLOW",
                "severity": data.get("severity", "MEDIUM").upper(),
                "confidence": float(data.get("confidence", 0.5)),
                "details": f"[{name}] {data.get('reason', 'N/A')}",
                "detection_method": f"AI_{name.upper()}"
            }
        except Exception:
            return {"threat_detected": False, "verdict": "ALLOW", "severity": "SAFE", "confidence": 0.0, "details": "AI Error", "detection_method": "FALLBACK"}

    def _format_response(self, result: Dict, start_time: datetime) -> Dict:
        latency = (datetime.now() - start_time).total_seconds() * 1000
        verdict = result.get("verdict")
        details = result.get("details")
        
        return {
            "threat_detected": result.get("threat_detected") or (verdict == "BLOCKED"),
            "verdict": verdict,
            "severity": result.get("severity"),
            "risk_score": result.get("confidence", 0.0),
            "confidence": result.get("confidence"),
            "detection_method": result.get("detection_method"),
            "threat_type": result.get("threat_type", "Sentinel Intelligence"),
            "details": details,
            "analysis": details, # Alias for dashboard consumption
            "policy_details": {
                "blocked_reasons": [details] if verdict == "BLOCKED" else []
            },
            "latency_ms": round(latency, 2),
            "timestamp": datetime.now().isoformat()
        }
