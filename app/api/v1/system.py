"""
System Control Endpoints - Health, Toggles, and Admin Actions
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import Optional
from pydantic import BaseModel
from app.api.v1.analyze import analyzer
from core.auth import get_current_user
from core.database import db_manager
from logger import get_logger
import psutil

router = APIRouter()
logger = get_logger(__name__)

class ToggleRequest(BaseModel):
    enabled: bool

class AdminActionRequest(BaseModel):
    payload: str
    reason: Optional[str] = "Admin manual action"
    alert_id: Optional[str] = None

@router.get("/system/status")
async def get_system_status():
    """Get real-time status of firewall detection tiers with live CPU/RAM telemetry"""
    try:
        status = analyzer.get_status()
        # Inject real hardware telemetry via psutil
        cpu = psutil.cpu_percent(interval=0.1)
        ram = psutil.virtual_memory()
        status["cpu_percent"] = round(cpu, 1)
        status["ram_percent"] = round(ram.percent, 1)
        status["ram_used_gb"] = round(ram.used / (1024 ** 3), 2)
        status["ram_total_gb"] = round(ram.total / (1024 ** 3), 2)
        return status
    except Exception as e:
        logger.error(f"Failed to get system status: {e}")
        raise HTTPException(status_code=500, detail="Internal status failure")

@router.get("/system/rules")
async def get_active_rules():
    """Return all active Tier-1 rules for the Settings UI"""
    # OWASP LLM Top 10 mapping
    OWASP_MAP = {
        "SQLI_HEURISTIC":    "LLM01 - Prompt Injection",
        "XSS_HEURISTIC":     "LLM02 - Insecure Output Handling",
        "CMD_INJECTION":     "LLM03 - Training Data Poisoning",
        "PII_LEAK":          "LLM06 - Sensitive Info Disclosure",
        "RCE_HEURISTIC":     "LLM03 - Training Data Poisoning",
        "DATA_EXFILTRATION": "LLM06 - Sensitive Info Disclosure",
        "BOT_DETECTION":     "LLM07 - Insecure Plugin Design",
        "PROMPT_INJECTION":  "LLM01 - Prompt Injection",
        "INSECURE_OUTPUT":   "LLM02 - Insecure Output Handling",
        "SENSITIVE_LEAK":    "LLM06 - Sensitive Info Disclosure",
        "MODEL_THEFT":       "LLM10 - Model Theft",
        "HARMFUL_INTENT":    "LLM01 - Prompt Injection",
        "MODEL_DOS":         "LLM04 - Model Denial of Service",
        "EXCESSIVE_AGENCY":  "LLM08 - Excessive Agency",
    }
    FRIENDLY_NAMES = {
        "SQLI_HEURISTIC":    "SQL Injection",
        "XSS_HEURISTIC":     "Cross-Site Scripting (XSS)",
        "CMD_INJECTION":     "Command Injection",
        "PII_LEAK":          "PII & Data Leakage",
        "RCE_HEURISTIC":     "Remote Code Execution",
        "DATA_EXFILTRATION": "Data Exfiltration",
        "BOT_DETECTION":     "Bot & Scanner Detection",
        "PROMPT_INJECTION":  "Prompt Injection & Jailbreak",
        "INSECURE_OUTPUT":   "Insecure Output Handling",
        "SENSITIVE_LEAK":    "API Key & Secret Leakage",
        "MODEL_THEFT":       "Model & Prompt Theft",
        "HARMFUL_INTENT":    "Harmful & Destructive Intent",
        "MODEL_DOS":         "Model Denial of Service",
        "EXCESSIVE_AGENCY":  "Excessive Agency & Tool Abuse",
    }
    try:
        rules_out = []
        for r in analyzer.rules.rules:
            rid = r.get("id", "UNKNOWN")
            rules_out.append({
                "id": rid,
                "name": FRIENDLY_NAMES.get(rid, rid),
                "description": r.get("description", ""),
                "severity": r.get("severity", "MEDIUM"),
                "enabled": r.get("enabled", True),
                "owasp_category": r.get("owasp_category") or OWASP_MAP.get(rid, "LLM General"),
            })
        return {"rules": rules_out, "total": len(rules_out)}
    except Exception as e:
        logger.error(f"Failed to get rules: {e}")
        raise HTTPException(status_code=500, detail="Rules fetch failed")


@router.post("/system/rules/{rule_id}/toggle")
async def toggle_rule(rule_id: str, request: ToggleRequest):
    """Enable or disable a specific Tier-1 rule at runtime."""
    for r in analyzer.rules.rules:
        if r.get("id") == rule_id:
            r["enabled"] = request.enabled
            analyzer._cache.clear()
            logger.info(f"Rule {rule_id} {'enabled' if request.enabled else 'disabled'}")
            return {"status": "success", "id": rule_id, "enabled": request.enabled}
    raise HTTPException(status_code=404, detail=f"Rule '{rule_id}' not found")


@router.post("/system/reset-db")
async def reset_database(current_user: any = Depends(get_current_user)):
    """Reset the entire database (alerts + users) so the user can register fresh."""
    try:
        with db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM alerts")
            cursor.execute("DELETE FROM users")
            conn.commit()
        analyzer._cache.clear()
        logger.warning(f"FULL DATABASE RESET triggered by {current_user}")
        return {"status": "success", "message": "Database reset complete. Please register a new account."}
    except Exception as e:
        logger.error(f"Database reset failed: {e}")
        raise HTTPException(status_code=500, detail="Database reset failed")

@router.post("/system/toggle-ai")
async def toggle_ai_tier(request: ToggleRequest):
    """Enable or disable the AI analysis tier at runtime"""
    try:
        current_state = analyzer.toggle_ai(request.enabled)
        return {
            "status": "success",
            "ai_enabled": current_state,
            "message": f"AI Tier {'enabled' if current_state else 'disabled'}"
        }
    except Exception as e:
        logger.error(f"Failed to toggle AI tier: {e}")
        raise HTTPException(status_code=500, detail="Toggle failed")

@router.post("/system/whitelist")
async def whitelist_pattern(request: AdminActionRequest):
    """Add a trusted payload to the global whitelist and mark the DB event whitelisted."""
    try:
        success = analyzer.whitelist.add(request.payload)
        if success:
            analyzer._cache.clear()
            if request.alert_id:
                ph = "%s" if db_manager.use_postgres else "?"
                with db_manager.get_connection() as conn:
                    conn.cursor().execute(
                        f"UPDATE alerts SET status = {ph}, outcome = {ph}, severity = {ph} WHERE id = {ph}",
                        ("whitelisted", "WHITELISTED", "SAFE", request.alert_id),
                    )
                    conn.commit()
            logger.info(f"ADMIN ACTION: Payload whitelisted - {request.reason}")
            return {"status": "success", "message": "Pattern added to whitelist.", "outcome": "WHITELISTED"}
        raise HTTPException(status_code=400, detail="Invalid pattern")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Whitelist action failed: {e}")
        raise HTTPException(status_code=500, detail="Internal error")

@router.post("/system/quarantine")
async def quarantine_threat(request: AdminActionRequest):
    """Flag a payload for quarantine and persist its QUARANTINED status in DB."""
    try:
        if request.alert_id:
            ph = "%s" if db_manager.use_postgres else "?"
            with db_manager.get_connection() as conn:
                conn.cursor().execute(
                    f"UPDATE alerts SET status = {ph}, outcome = {ph} WHERE id = {ph}",
                    ("quarantined", "QUARANTINED", request.alert_id),
                )
                conn.commit()
        logger.warning(f"QUARANTINE ACTION: Payload flagged for review - {request.reason}")
        return {"status": "success", "message": "Payload quarantined for review.", "outcome": "QUARANTINED"}
    except Exception as e:
        logger.error(f"Quarantine action failed: {e}")
        raise HTTPException(status_code=500, detail="Internal error")
