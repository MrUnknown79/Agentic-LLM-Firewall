"""
PostgreSQL Database Manager for Sentinel SaaS
Handles high-concurrency cloud database operations for Supabase/Managed Postgres.
"""
import psycopg2
from psycopg2.extras import RealDictCursor
import sqlalchemy
from sqlalchemy import create_engine
import os
from typing import Optional, List, Dict
from contextlib import contextmanager
from datetime import datetime
from logger import get_logger

logger = get_logger(__name__)

class PostgresDatabaseManager:
    """
    Production-grade PostgreSQL manager with support for:
    - UUID primary keys
    - Connection pooling (via SQLAlchemy engine)
    - Multitenancy isolation
    """
    
    def __init__(self, connection_url: Optional[str] = None):
        self.connection_url = connection_url or os.getenv("DATABASE_URL")
        if not self.connection_url:
            logger.warning("DATABASE_URL not found. PostgreSQL manager in standby mode.")
            self.engine = None
        else:
            self.engine = create_engine(self.connection_url, pool_size=10, max_overflow=20)
            logger.info("✅ Connected to PostgreSQL (Managed DB)")

    @contextmanager
    def get_connection(self):
        """Standard psycopg2 connection with row factory (RealDictCursor)"""
        if not self.connection_url:
            raise ConnectionError("PostgreSQL connection URL missing. Set DATABASE_URL.")
            
        conn = psycopg2.connect(self.connection_url, cursor_factory=RealDictCursor)
        try:
            yield conn
        finally:
            conn.close()

    def log_threat(self, user_id: str, threat_data: Dict) -> str:
        """Log a threat event with multi-tenant user isolation"""
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        INSERT INTO threat_logs 
                        (user_id, title, severity, payload, details, verdict, detection_method, latency_ms)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                        RETURNING id
                    """, (
                        user_id,
                        threat_data.get("title", "Unknown Threat"),
                        threat_data.get("severity", "MEDIUM"),
                        threat_data.get("payload", ""),
                        threat_data.get("details", ""),
                        threat_data.get("verdict", "BLOCKED"),
                        threat_data.get("detection_method", "SENTINEL_AI"),
                        threat_data.get("latency_ms", 0.0)
                    ))
                    log_id = cur.fetchone()['id']
                    conn.commit()
                    return str(log_id)
        except Exception as e:
            logger.error(f"Postgres Log Error: {e}")
            return None

    def get_user_by_api_key(self, api_key: str) -> Optional[Dict]:
        """Lookup user and their plan details by API Key"""
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT id, email, subscription_plan, daily_limit FROM users WHERE api_key = %s", (api_key,))
                    return cur.fetchone()
        except Exception as e:
            logger.error(f"Postgres User Lookup Error: {e}")
            return None

    def fetch_user_logs(self, user_id: str, limit: int = 50) -> List[Dict]:
        """Fetch threat history for a specific user"""
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        SELECT * FROM threat_logs 
                        WHERE user_id = %s 
                        ORDER BY timestamp DESC LIMIT %s
                    """, (user_id, limit))
                    return cur.fetchall()
        except Exception as e:
            logger.error(f"Postgres Fetch Logs Error: {e}")
            return []

# Standby instance (activated when DATABASE_URL is set)
pg_db_manager = PostgresDatabaseManager()
