"""
Two-Tier Threat Analyzer with Whitelisting support
"""
import json
import os
import asyncio
import hashlib
import time
from collections import OrderedDict
from typing import Dict, Optional, Tuple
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
        
        # Fast in-memory SHA-256 TTL cache (30s TTL, max 512 entries)
        self._cache: OrderedDict[str, Tuple[float, Dict]] = OrderedDict()
        self._cache_ttl = float(os.getenv("ANALYZER_CACHE_TTL", "30"))
        self._cache_max_size = 512
        
        if self.ai_enabled:
            self.reload_models()
        
        logger.info(f"✅ AEGIS Security Engine Initialized (AI Enabled: {self.ai_enabled})")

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
        self._cache.clear()
        if enabled and not self.primary_judge:
            self.reload_models()
        return self.ai_enabled

    def _get_cached(self, payload_hash: str) -> Optional[Dict]:
        """Return cached analysis result if present and not expired."""
        entry = self._cache.get(payload_hash)
        if not entry:
            return None
        cached_at, cached_result = entry
        if time.monotonic() - cached_at > self._cache_ttl:
            self._cache.pop(payload_hash, None)
            return None
        self._cache.move_to_end(payload_hash)
        return dict(cached_result)

    def _set_cached(self, payload_hash: str, result: Dict) -> None:
        """Store analysis result in bounded LRU+TTL cache."""
        self._cache[payload_hash] = (time.monotonic(), dict(result))
        self._cache.move_to_end(payload_hash)
        while len(self._cache) > self._cache_max_size:
            self._cache.popitem(last=False)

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

        # --- PHASE 0.5: IN-MEMORY SHA-256 TTL CACHE (<1ms) ---
        payload_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        cached = self._get_cached(payload_hash)
        if cached is not None:
            cached["latency_ms"] = round((datetime.now() - start_time).total_seconds() * 1000, 2)
            cached["timestamp"] = datetime.now().isoformat()
            cached["cached"] = True
            return cached
        
        # --- TIER 1: RULE-BASED (Fast Path) ---
        rule_result = self.rules.check(payload)
        if rule_result["is_threat"]:
            formatted = self._format_response(rule_result, start_time)
            self._set_cached(payload_hash, formatted)
            return formatted
        
        # --- TIER 2: AI ENSEMBLE ---
        if not self.ai_enabled or not self.tier2_active:
            formatted = self._format_response({
                "verdict": "ALLOW",
                "severity": "SAFE",
                "detection_method": "RULE_BASED",
                "confidence": 0.5,
                "details": "No rule-based threats; AI tier inactive."
            }, start_time)
            self._set_cached(payload_hash, formatted)
            return formatted

        primary_res = await self._ai_judge_call(self.primary_judge, payload, "Primary")
        
        if self.auditor_judge and (primary_res["threat_detected"] or primary_res["confidence"] < 0.8):
            audit_res = await self._ai_judge_call(self.auditor_judge, payload, "Auditor")
            final_verdict = "BLOCKED" if (primary_res["threat_detected"] or audit_res["threat_detected"]) else "ALLOW"
            formatted = self._format_response({
                "verdict": final_verdict,
                "severity": primary_res["severity"] if primary_res["threat_detected"] else audit_res["severity"],
                "detection_method": "AI_ENSEMBLE",
                "confidence": max(primary_res["confidence"], audit_res["confidence"]),
                "details": f"Ensemble: {primary_res['verdict']} (P) + {audit_res['verdict']} (A)"
            }, start_time)
            self._set_cached(payload_hash, formatted)
            return formatted
        
        formatted = self._format_response(primary_res, start_time)
        self._set_cached(payload_hash, formatted)
        return formatted

    async def _ai_judge_call(self, model: Llama, payload: str, name: str) -> Dict:
        prompt = f"""<system>You are a security auditor. Analyze for threats. Respond ONLY in JSON.
Input: "{payload}"
</system>
Response: {{"threat": """

        try:
            response = await asyncio.to_thread(
                model, 
                prompt, 
                max_tokens=90, 
                temperature=0.0,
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
            "threat_type": result.get("threat_type", "AEGIS Intelligence"),
            "details": details,
            "analysis": details, # Alias for dashboard consumption
            "policy_details": {
                "blocked_reasons": [details] if verdict == "BLOCKED" else []
            },
            "latency_ms": round(latency, 2),
            "timestamp": datetime.now().isoformat()
        }
