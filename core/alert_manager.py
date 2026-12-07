"""
Alert management system for the firewall.

Provides secure alert creation, retrieval, and status management with
comprehensive input validation and professional error handling.
"""

import re
import uuid
from typing import List, Dict, Optional
from datetime import datetime
from core.database import db_manager
from logger import get_logger
from config import config

logger = get_logger(__name__)


class AlertManager:
    """
    Manages security alerts with validation and database operations.
    
    Implements input sanitization, validation, and secure database
    operations for alert management.
    """
    
    def __init__(self):
        """Initialize alert manager."""
        self.max_title_length = 200
        self.max_source_length = 100
        self.max_desc_length = 1000
    
    def _validate_severity(self, severity: str) -> None:
        """
        Validate severity level.
        
        Args:
            severity: Severity level to validate
            
        Raises:
            ValueError: If severity is invalid
        """
        if severity not in config.security.allowed_severities:
            raise ValueError(
                f"Invalid severity '{severity}'. "
                f"Must be one of: {', '.join(config.security.allowed_severities)}"
            )
    
    def _validate_alert_id(self, alert_id: str) -> None:
        """
        Validate alert ID format to prevent injection.
        
        Args:
            alert_id: Alert ID to validate
            
        Raises:
            ValueError: If alert ID format is invalid
        """
        if not re.match(config.security.alert_id_pattern, alert_id):
            raise ValueError(f"Invalid alert ID format: {alert_id}")
    
    def _sanitize_input(self, text: str, max_length: int) -> str:
        """
        Sanitize and truncate input text.
        
        Args:
            text: Input text to sanitize
            max_length: Maximum allowed length
            
        Returns:
            Sanitized and truncated text
        """
        if not isinstance(text, str):
            text = str(text)
        
        # Remove null bytes and control characters
        text = ''.join(char for char in text if char.isprintable() or char.isspace())
        
        # Truncate to max length
        if len(text) > max_length:
            text = text[:max_length]
            logger.warning(f"Input truncated to {max_length} characters")
        
        return text.strip()
    
    def add_alert(
        self,
        title: str,
        severity: str,
        source: str,
        payload: str,
        desc: str,
        status: str = "active",
        outcome: Optional[str] = None
    ) -> Dict:
        """
        Create a new security alert with validation.
        
        Args:
            title: Alert title
            severity: Severity level (CRITICAL, HIGH, MEDIUM, LOW)
            source: Source of the alert
            payload: Payload content
            desc: Alert description
            
        Returns:
            Dictionary containing alert details
            
        Raises:
            ValueError: If validation fails
        """
        # Validate severity
        self._validate_severity(severity)
        
        # Sanitize inputs
        title = self._sanitize_input(title, self.max_title_length)
        source = self._sanitize_input(source, self.max_source_length)
        desc = self._sanitize_input(desc, self.max_desc_length)
        payload = self._sanitize_input(payload, config.security.max_input_length)
        
        # Generate secure alert ID
        alert_id = f"SGNL-{uuid.uuid4().hex[:6].upper()}"
        time_str = datetime.now().isoformat()
        
        ph = "%s" if db_manager.use_postgres else "?"
        try:
            with db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(f'''
                    INSERT INTO alerts (id, title, severity, source, payload, desc, time, status, outcome)
                    VALUES ({ph}, {ph}, {ph}, {ph}, {ph}, {ph}, {ph}, {ph}, {ph})
                ''', (alert_id, title, severity, source, payload, desc, time_str, status, outcome))
                conn.commit()
            
            logger.info(f"Alert created: {alert_id} [{severity}] {title}")
            
            return {
                "id": alert_id,
                "title": title,
                "severity": severity,
                "source": source,
                "payload": payload,
                "desc": desc,
                "time": time_str,
                "status": status
            }
        
        except Exception as e:
            logger.error(f"Failed to create alert: {e}")
            raise
    
    def get_alerts(self, status: Optional[str] = None) -> List[Dict]:
        """
        Retrieve alerts with optional status filter.
        
        Args:
            status: Optional status filter ('active' or 'resolved')
            
        Returns:
            List of alert dictionaries
        """
        ph = "%s" if db_manager.use_postgres else "?"
        try:
            with db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                if status:
                    # Validate status to prevent injection
                    if status not in ('active', 'resolved'):
                        raise ValueError(f"Invalid status: {status}")
                    
                    cursor.execute(
                        f'SELECT * FROM alerts WHERE status = {ph} ORDER BY created_at DESC LIMIT 100',
                        (status,)
                    )
                else:
                    cursor.execute('SELECT * FROM alerts ORDER BY created_at DESC LIMIT 100')
                
                rows = cursor.fetchall()
                return [dict(row) for row in rows]
        
        except Exception as e:
            logger.error(f"Failed to retrieve alerts: {e}")
            return []
    
    def update_alert_status(self, alert_id: str, action: str) -> Optional[Dict]:
        """
        Update alert status based on action.
        
        Args:
            alert_id: Alert ID to update
            action: Action taken ('QUARANTINE' or 'WHITELIST')
            
        Returns:
            Updated alert dictionary or None if not found
            
        Raises:
            ValueError: If validation fails
        """
        # Validate alert ID format
        self._validate_alert_id(alert_id)
        
        # Validate action
        if action not in ('QUARANTINE', 'WHITELIST'):
            raise ValueError(f"Invalid action: {action}")
        
        outcome = "MITIGATED" if action == "QUARANTINE" else "LOGGED"
        ph = "%s" if db_manager.use_postgres else "?"
        
        try:
            with db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(f'''
                    UPDATE alerts 
                    SET status = {ph}, outcome = {ph}
                    WHERE id = {ph}
                ''', ("resolved", outcome, alert_id))
                
                if cursor.rowcount == 0:
                    logger.warning(f"Alert not found: {alert_id}")
                    return None
                
                conn.commit()
                
                # Retrieve updated record
                cursor.execute(f'SELECT * FROM alerts WHERE id = {ph}', (alert_id,))
                row = cursor.fetchone()
                
                if row:
                    logger.info(f"Alert updated: {alert_id} -> {action} ({outcome})")
                    return dict(row)
                
                return None
        
        except Exception as e:
            logger.error(f"Failed to update alert {alert_id}: {e}")
            raise
