"""
Analyze Endpoint — Main Firewall Inspection API
----------------------------------------------
Where this connects:
- Calls TwoTierAnalyzer (app/risk_engine/analyzer.py) -> Tier 1 (YAML rules) + Tier 2 (Phi-3.5 AI)
- Saves every tested command into `alerts` table (shown in Dashboard Feed & HistoryView)
- Saves every tested command into `training_samples` table + `data/training_data.jsonl`
  so you can open firewall.db or use the JSONL file to test and fine-tune other AI models.
"""
import json
from pathlib import Path
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from app.core.security import AnalyzeRequest
from app.api.middleware.rate_limit import rate_limit_dependency
from app.risk_engine.analyzer import TwoTierAnalyzer
from core.auth import get_current_user
from core.alert_manager import AlertManager
from core.database import db_manager
from config import config
from logger import get_logger

router = APIRouter()
logger = get_logger(__name__)

# Single shared instances used across API requests
analyzer = TwoTierAnalyzer()
alert_manager = AlertManager()


def _build_training_jsonl(result: dict, payload: str) -> str:
    """Format one test run into standard chat JSONL so any AI trainer can load it directly."""
    is_threat = bool(result.get("threat_detected"))
    record = {
        "messages": [
            {"role": "system", "content": "You are AEGIS security AI. Classify inputs as SAFE or THREAT."},
            {"role": "user", "content": payload},
            {
                "role": "assistant",
                "content": json.dumps({
                    "verdict": "THREAT" if is_threat else "SAFE",
                    "severity": result.get("severity", "SAFE"),
                    "threat_type": result.get("threat_type", "SAFE_ALLOW"),
                    "detection_method": result.get("detection_method", "RULE_BASED"),
                    "confidence": float(result.get("confidence") or 0.0),
                }),
            },
        ]
    }
    return json.dumps(record)


def _persist_analysis_event(result: dict, payload: str, source_ip: str | None) -> None:
    """
    Runs in the background after sending the API response (0ms delay to caller).
    1) Saves to `alerts` table (used by Dashboard Feed, Event Archive, and Insights).
    2) Saves to `training_samples` table + `data/training_data.jsonl` (for AI fine-tuning).
    """
    try:
        is_threat = bool(result.get("threat_detected"))
        severity = (result.get("severity") or ("MEDIUM" if is_threat else "SAFE")).upper()
        if severity not in config.security.allowed_severities:
            severity = "MEDIUM" if is_threat else "SAFE"
        threat_type = result.get("threat_type") or ("Threat Detected" if is_threat else "SAFE_ALLOW")
        verdict = result.get("verdict") or ("BLOCKED" if is_threat else "ALLOW")
        method = result.get("detection_method") or "AEGIS_DETECTION"

        # Part 1: Save to Dashboard/History DB (`alerts` table in firewall.db)
        alert_manager.add_alert(
            title=threat_type,
            severity=severity,
            source=source_ip or "api_ingress",
            payload=payload,
            desc=result.get("details") or method,
            status="active" if is_threat else "allowed",
            outcome=verdict,
        )

        # Part 2: Save to Fine-Tuning DB (`training_samples` table + `data/training_data.jsonl`)
        jsonl_line = _build_training_jsonl(result, payload)
        db_manager.save_training_sample(
            payload=payload,
            verdict=verdict,
            severity=severity,
            threat_type=threat_type,
            detection_method=method,
            confidence=float(result.get("confidence") or 0.0),
            latency_ms=float(result.get("latency_ms") or 0.0),
            chat_jsonl=jsonl_line,
        )
        training_file = Path("data/training_data.jsonl")
        training_file.parent.mkdir(parents=True, exist_ok=True)
        with open(training_file, "a", encoding="utf-8") as f:
            f.write(jsonl_line + "\n")
    except Exception as e:
        logger.error(f"Background alert/training persistence failed: {e}")


@router.post("/analyze", dependencies=[Depends(rate_limit_dependency)])
async def analyze_threat(
    request: AnalyzeRequest,
    background_tasks: BackgroundTasks,
    current_user: any = Depends(get_current_user),
):
    """
    Analyze input for security threats using two-tier detection
    
    **Authentication Required** (X-API-Key, X-API-Token, or Bearer JWT)
    - threat_detected: boolean
    - verdict: ALLOW/BLOCKED
    - severity: SAFE/LOW/MEDIUM/HIGH/CRITICAL
    - confidence: 0.0-1.0
    - detection_method: RULE_BASED/AI_PRIMARY/WHITELISTED
    - details: explanation
    """
    try:
        result = await analyzer.analyze(request.payload)
        
        if result["threat_detected"]:
            logger.warning(
                f"Threat detected: {result['threat_type']} "
                f"(confidence: {result['confidence']}, "
                f"source: {request.source_ip or 'unknown'})"
            )

        # Permanently save every tested command/payload until manually deleted
        background_tasks.add_task(
            _persist_analysis_event,
            result,
            request.payload,
            request.source_ip,
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        raise HTTPException(
            status_code=500,
            detail="Analysis failed. Please try again."
        )
