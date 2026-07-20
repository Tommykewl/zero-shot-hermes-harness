"""Audit logging module for query tracking and compliance."""
from __future__ import annotations

import logging
import json
from typing import Dict, Any
from datetime import datetime
from sqlalchemy import text
from src.database import get_engine

logger = logging.getLogger(__name__)


class AuditLogger:
    """Handles audit logging for query tracking and compliance."""
    
    def __init__(self, engine):
        self.engine = engine
        self._ensure_audit_table()
    
    def _ensure_audit_table(self):
        """Ensure the audit log table exists."""
        try:
            with self.engine.connect() as connection:
                # Create audit table if it doesn't exist (for SQLite/PostgreSQL)
                create_table_sql = """
                CREATE TABLE IF NOT EXISTS query_audit_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    session_id TEXT,
                    user_query TEXT,
                    sql_query TEXT,
                    results_count INTEGER,
                    execution_time_ms INTEGER,
                    query_error TEXT,
                    retry_count INTEGER,
                    user_id TEXT
                )
                """
                # For SQLite, we need to check if table exists differently
                # This is a simplified version - in production you'd use proper migrations
                connection.execute(text(create_table_sql))
                connection.commit()
                logger.debug("Audit table ensured")
        except Exception as e:
            # If we can't create table, we'll log to file instead
            logger.warning(f"Could not create audit table: {e}")
    
    def log_query(self, audit_entry: Dict[str, Any]):
        """
        Log a query execution for audit purposes.
        
        Args:
            audit_entry: Dictionary containing audit information
        """
        try:
            # Try to log to database
            with self.engine.connect() as connection:
                insert_sql = """
                INSERT INTO query_audit_log 
                (timestamp, session_id, user_query, sql_query, results_count, 
                 execution_time_ms, query_error, retry_count, user_id)
                VALUES 
                (:timestamp, :session_id, :user_query, :sql_query, :results_count,
                 :execution_time_ms, :query_error, :retry_count, :user_id)
                """
                
                connection.execute(text(insert_sql), {
                    "timestamp": audit_entry.get("timestamp", datetime.utcnow().isoformat()),
                    "session_id": audit_entry.get("session_id"),
                    "user_query": audit_entry.get("user_query", ""),
                    "sql_query": audit_entry.get("sql_query", ""),
                    "results_count": audit_entry.get("results_count", 0),
                    "execution_time_ms": audit_entry.get("execution_time_ms", 0),
                    "query_error": audit_entry.get("query_error"),
                    "retry_count": audit_entry.get("retry_count", 0),
                    "user_id": audit_entry.get("user_id", "unknown")
                })
                connection.commit()
                
            logger.info(f"Audit logged for session {audit_entry.get('session_id')}")
            
        except Exception as e:
            # Fallback to file logging if database fails
            logger.warning(f"Failed to log to database, using file logging: {e}")
            self._log_to_file(audit_entry)
    
    def _log_to_file(self, audit_entry: Dict[str, Any]):
        """Fallback method to log audit entries to file."""
        try:
            log_entry = json.dumps(audit_entry, default=str)
            logger.info(f"AUDIT: {log_entry}")
        except Exception as e:
            logger.error(f"Failed to log audit entry to file: {e}")
    
    def get_audit_logs(self, session_id: str = None, limit: int = 100) -> list[dict]:
        """
        Retrieve audit logs.
        
        Args:
            session_id: Optional session ID to filter by
            limit: Maximum number of records to return
            
        Returns:
            List of audit log entries
        """
        try:
            with self.engine.connect() as connection:
                if session_id:
                    query = """
                    SELECT * FROM query_audit_log 
                    WHERE session_id = :session_id 
                    ORDER BY timestamp DESC 
                    LIMIT :limit
                    """
                    result = connection.execute(text(query), {
                        "session_id": session_id,
                        "limit": limit
                    })
                else:
                    query = """
                    SELECT * FROM query_audit_log 
                    ORDER BY timestamp DESC 
                    LIMIT :limit
                    """
                    result = connection.execute(text(query), {"limit": limit})
                
                # Convert to list of dicts
                logs = []
                for row in result:
                    if hasattr(row, '_mapping'):
                        logs.append(dict(row._mapping))
                    else:
                        logs.append(dict(zip(result.keys(), row)))
                
                return logs
                
        except Exception as e:
            logger.error(f"Failed to retrieve audit logs: {e}")
            return []


# Global audit logger instance (will be initialized when engine is available)
_audit_logger: AuditLogger | None = None


def get_audit_logger() -> AuditLogger:
    """Get or create the audit logger instance."""
    global _audit_logger
    if _audit_logger is None:
        _audit_logger = AuditLogger(get_engine())
    return _audit_logger