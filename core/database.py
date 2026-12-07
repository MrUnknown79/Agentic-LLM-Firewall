"""
Database management for the firewall system.

Provides secure, professional database operations with proper
connection management, validation, and error handling.
"""

import sqlite3
import os
from typing import Optional
from contextlib import contextmanager
from logger import get_logger
from config import config

logger = get_logger(__name__)


# Import Postgres manager for Hybrid support
from core.postgres_db import pg_db_manager

class DatabaseManager:
    """
    Unified Database Manager for AEGIS.
    Supports Hybrid Mode:
    - SWITCH: Use PostgreSQL (Supabase) if DATABASE_URL is set.
    - FALLBACK: Use local SQLite for development.
    """
    
    def __init__(self, db_name: Optional[str] = None):
        """
        Initialize database manager.
        
        Args:
            db_name: Database file name (uses config default if not provided)
        """
        self.db_name = db_name or config.database.name
        db_url = os.getenv("DATABASE_URL", "")
        self.use_postgres = db_url.startswith("postgresql")
        
        if self.use_postgres:
            logger.info("📡 DatabaseManager: Hybrid Mode -> POSTGRESQL (Cloud)")
        else:
            logger.info("📂 DatabaseManager: Hybrid Mode -> SQLITE (Local)")
            self._validate_db_path()
            self._initialize_schema()
    
    def _validate_db_path(self) -> None:
        """Validate database path to prevent directory traversal."""
        if '..' in self.db_name or self.db_name.startswith('/'):
            raise ValueError("Invalid database path: potential directory traversal")
        
        # Ensure database is in current directory or subdirectory
        db_path = os.path.abspath(self.db_name)
        current_dir = os.path.abspath(os.getcwd())
        
        if not db_path.startswith(current_dir):
            raise ValueError("Database must be in current directory or subdirectory")
    
    @contextmanager
    def get_connection(self):
        """Standard Connection context with Hybrid support"""
        if self.use_postgres:
            # Yield Postgres connection
            conn = pg_db_manager.get_connection()
            with conn as c:
                yield c
        else:
            # Yield SQLite connection
            conn = None
            try:
                conn = sqlite3.connect(
                    self.db_name,
                    timeout=config.database.timeout,
                    check_same_thread=config.database.check_same_thread
                )
                conn.row_factory = sqlite3.Row
                yield conn
            except sqlite3.Error as e:
                logger.error(f"SQLite error: {e}")
                raise
            finally:
                if conn:
                    conn.close()
    
    def _initialize_schema(self) -> None:
        """Initialize SQLite schema (PG schema is managed via postgres_schema.sql)"""
        if self.use_postgres: return # Managed via SQL Editor in SaaS
        
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                # Create main table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS alerts (
                        id TEXT PRIMARY KEY,
                        title TEXT NOT NULL,
                        severity TEXT NOT NULL,
                        source TEXT NOT NULL,
                        payload TEXT NOT NULL,
                        desc TEXT,
                        time TEXT NOT NULL,
                        status TEXT NOT NULL,
                        outcome TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Create indexes
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_alerts_status ON alerts(status)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_alerts_severity ON alerts(severity)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_alerts_created ON alerts(created_at)')
                
                # Users table -> stores registered dashboard accounts and their n8n API keys
                # Linked with: core/auth.py & app/api/v1/auth.py
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS users (
                        email TEXT PRIMARY KEY,
                        password_hash TEXT NOT NULL,
                        api_key TEXT UNIQUE,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')

                # Training samples table -> saves every Tier-1 (Rule) and Tier-2 (AI) test run
                # in a clean format so you can open firewall.db or export to fine-tune other AIs.
                # Linked with: app/api/v1/analyze.py & data/training_data.jsonl
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS training_samples (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        payload TEXT NOT NULL,
                        verdict TEXT NOT NULL,
                        severity TEXT NOT NULL,
                        threat_type TEXT NOT NULL,
                        detection_method TEXT NOT NULL,
                        confidence REAL NOT NULL,
                        latency_ms REAL NOT NULL,
                        chat_jsonl TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                conn.commit()
                logger.info("Local SQLite schema verified.")
        except Exception as e:
            logger.error(f"Schema init failed: {e}")

    def create_user(self, email: str, password_hash: str, api_key: Optional[str] = None) -> None:
        """Create a new user (Hybrid)"""
        try:
            if self.use_postgres:
                # Note: PG also needs a UUID, handled by schema default
                with self.get_connection() as conn:
                    with conn.cursor() as cur:
                        cur.execute(
                            "INSERT INTO users (email, password_hash, api_key) VALUES (%s, %s, %s)",
                            (email, password_hash, api_key)
                        )
                        conn.commit()
            else:
                with self.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute(
                        "INSERT INTO users (email, password_hash, api_key) VALUES (?, ?, ?)",
                        (email, password_hash, api_key)
                    )
                    conn.commit()
            logger.info(f"User created: {email}")
        except (sqlite3.IntegrityError, Exception) as e: # Catch IntegrityError for SQLite, general Exception for PG
            if isinstance(e, sqlite3.IntegrityError) or "duplicate key value violates unique constraint" in str(e):
                raise ValueError("User already exists")
            logger.error(f"Failed to create user: {e}")
            raise

    def update_user_api_key(self, email: str, api_key: str) -> None:
        """Update or generate a new API key for a user."""
        try:
            if self.use_postgres:
                with self.get_connection() as conn:
                    with conn.cursor() as cur:
                        cur.execute(
                            "UPDATE users SET api_key = %s WHERE email = %s",
                            (api_key, email)
                        )
                        conn.commit()
            else:
                with self.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute(
                        "UPDATE users SET api_key = ? WHERE email = ?",
                        (api_key, email)
                    )
                    conn.commit()
            logger.info(f"API Key updated for: {email}")
        except Exception as e:
            logger.error(f"Failed to update API Key: {e}")
            raise

    def has_users(self) -> bool:
        """Check if any users exist in the database."""
        try:
            if self.use_postgres:
                with self.get_connection() as conn:
                    with conn.cursor() as cur:
                        cur.execute("SELECT COUNT(*) FROM users")
                        count = cur.fetchone()[0]
                        return count > 0
            else:
                with self.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("SELECT COUNT(*) FROM users")
                    count = cursor.fetchone()[0]
                    return count > 0
        except Exception as e:
            logger.error(f"Failed to check user count: {e}")
            return False

    def get_user(self, email: str):
        """Retrieve user by email (Hybrid)"""
        try:
            if self.use_postgres:
                with self.get_connection() as conn:
                    with conn.cursor() as cur:
                        cur.execute("SELECT email, password_hash, api_key FROM users WHERE email = %s", (email,))
                        return cur.fetchone()
            else:
                with self.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("SELECT email, password_hash, api_key FROM users WHERE email = ?", (email,))
                    return cursor.fetchone()
        except Exception as e:
            logger.error(f"Failed to get user: {e}")
            raise

    def get_user_by_api_key(self, api_key: str):
        """Lookup user by API Key (Hybrid)"""
        try:
            if self.use_postgres:
                res = pg_db_manager.get_user_by_api_key(api_key)
                return res["email"] if res else None
            else:
                with self.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("SELECT email FROM users WHERE api_key = ?", (api_key,))
                    res = cursor.fetchone()
                    return res["email"] if res else None
        except Exception as e:
            logger.error(f"Failed to lookup user by API Key: {e}")
            return None

    def clear_alerts(self) -> None:
        """Clear all alerts from the database (Hybrid)."""
        try:
            with self.get_connection() as conn:
                if self.use_postgres:
                    with conn.cursor() as cur:
                        cur.execute("DELETE FROM threat_logs")
                        conn.commit()
                else:
                    cursor = conn.cursor()
                    cursor.execute("DELETE FROM alerts")
                    conn.commit()
                logger.info("All logs cleared from database")
        except Exception as e:
            logger.error(f"Failed to clear alerts: {e}")
            raise

    def check_health(self) -> bool:
        """Check if database is accessible and responsive (Hybrid)."""
        try:
            with self.get_connection() as conn:
                if self.use_postgres:
                    with conn.cursor() as cur:
                        cur.execute("SELECT 1")
                        return cur.fetchone()['?column?'] == 1 or cur.fetchone()[0] == 1
                else:
                    cursor = conn.cursor()
                    cursor.execute("SELECT 1")
                    return cursor.fetchone()[0] == 1
        except Exception:
            return False

    def save_training_sample(
        self,
        payload: str,
        verdict: str,
        severity: str,
        threat_type: str,
        detection_method: str,
        confidence: float,
        latency_ms: float,
        chat_jsonl: str,
    ) -> None:
        """
        Save one analyzed test run (from Tier-1 rules or Tier-2 AI) into SQLite/Postgres.
        Linked with: app/api/v1/analyze.py & data/training_data.jsonl for fine-tuning.
        """
        ph = "%s" if self.use_postgres else "?"
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    f"""
                    INSERT INTO training_samples
                    (payload, verdict, severity, threat_type, detection_method, confidence, latency_ms, chat_jsonl)
                    VALUES ({ph}, {ph}, {ph}, {ph}, {ph}, {ph}, {ph}, {ph})
                    """,
                    (payload, verdict, severity, threat_type, detection_method, confidence, latency_ms, chat_jsonl),
                )
                conn.commit()
        except Exception as e:
            logger.error(f"Failed to save training sample: {e}")


# Global database manager instance
db_manager = DatabaseManager()


def get_db():
    """
    Get a database connection (Hybrid compatibility function).
    """
    if db_manager.use_postgres:
        import psycopg2
        from psycopg2.extras import RealDictCursor
        return psycopg2.connect(pg_db_manager.connection_url, cursor_factory=RealDictCursor)
    
    conn = sqlite3.connect(
        config.database.name,
        timeout=config.database.timeout,
        check_same_thread=config.database.check_same_thread
    )
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Legacy init function - now handled by DatabaseManager constructor."""
    pass
