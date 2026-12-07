"""
Threats endpoint - View real threat logs from database
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional
from datetime import datetime, timedelta
from core.auth import get_current_user
from core.database import db_manager
from logger import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.get("/threats")
async def get_threats(
    limit: int = Query(100, ge=1, le=1000),
    severity: Optional[str] = Query(None, pattern="^(SAFE|LOW|MEDIUM|HIGH|CRITICAL)$"),
    hours: int = Query(24, ge=1, le=8760),
    current_user: str = Depends(get_current_user)
):
    """
    Get recent threat logs from the database
    
    **Authentication Required**
    """
    try:
        ph = "%s" if db_manager.use_postgres else "?"
        time_cutoff = (datetime.now() - timedelta(hours=hours)).isoformat()
        
        query = f"SELECT * FROM alerts WHERE time >= {ph}"
        params = [time_cutoff]
        
        if severity:
            query += f" AND severity = {ph}"
            params.append(severity.upper())
            
        query += f" ORDER BY created_at DESC LIMIT {ph}"
        params.append(limit)
        
        threats = []
        with db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, tuple(params))
            rows = cursor.fetchall()
            for r in rows:
                row_dict = dict(r)
                status_val = row_dict.get("status", "active")
                outcome_val = row_dict.get("outcome")
                threats.append({
                    "id": row_dict.get("id"),
                    "timestamp": row_dict.get("time") or row_dict.get("created_at"),
                    "payload": row_dict.get("payload", ""),
                    "verdict": "BLOCKED" if status_val in ("active", "quarantined") else "ALLOW",
                    "status": status_val,
                    "outcome": outcome_val,
                    "severity": row_dict.get("severity", "MEDIUM"),
                    "threat_type": row_dict.get("title", "Threat Detected"),
                    "detection_method": row_dict.get("desc", "AEGIS_DETECTION"),
                    "confidence": 1.0,
                    "source_ip": row_dict.get("source", "client")
                })
        
        return {
            "total": len(threats),
            "threats": threats,
            "time_window_hours": hours
        }
        
    except Exception as e:
        logger.error(f"Failed to fetch threats: {e}")
        return {
            "total": 0,
            "threats": [],
            "error": "Failed to fetch threat logs"
        }


@router.delete("/threats/{alert_id}")
async def delete_threat(
    alert_id: str,
    current_user: str = Depends(get_current_user),
):
    """Manually delete a single saved test/threat record."""
    try:
        ph = "%s" if db_manager.use_postgres else "?"
        with db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(f"DELETE FROM alerts WHERE id = {ph}", (alert_id,))
            deleted = cursor.rowcount
            conn.commit()
        if deleted == 0:
            raise HTTPException(status_code=404, detail="Event not found")
        return {"status": "success", "deleted_id": alert_id}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete threat {alert_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete record")


@router.delete("/threats")
async def clear_all_threats(current_user: str = Depends(get_current_user)):
    """Manually clear all saved test/threat records."""
    try:
        with db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM alerts")
            conn.commit()
        logger.info(f"All saved threat/test history cleared by {current_user}")
        return {"status": "success", "message": "All saved history deleted"}
    except Exception as e:
        logger.error(f"Failed to clear threats: {e}")
        raise HTTPException(status_code=500, detail="Failed to clear history")
