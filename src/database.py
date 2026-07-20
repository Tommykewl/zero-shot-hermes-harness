"""Database module for MsSQL connection pooling."""
from __future__ import annotations

import pyodbc
from sqlalchemy import create_engine, text
from sqlalchemy.pool import QueuePool
from sqlalchemy.engine import Engine
from src.config.settings import get_settings
import logging

logger = logging.getLogger(__name__)

# Global engine instance
_engine: Engine | None = None


def get_engine() -> Engine:
    """Get or create the SQLAlchemy engine with connection pooling."""
    global _engine
    if _engine is None:
        settings = get_settings()
        # For development, use SQLite if no database URL is provided
        database_url = settings.database_url
        if database_url.startswith("sqlite"):
            # SQLite configuration for development
            _engine = create_engine(
                database_url,
                connect_args={"check_same_thread": False},
                poolclass=QueuePool,
                pool_size=5,
                max_overflow=10,
            )
        else:
            # MsSQL configuration for production
            # Assuming database_url is in format: mssql+pyodbc://user:password@server/database?driver=ODBC+Driver+17+for+SQL+Server
            _engine = create_engine(
                database_url,
                poolclass=QueuePool,
                pool_size=10,
                max_overflow=20,
                pool_timeout=30,
                pool_recycle=1800,
                pool_pre_ping=True,
            )
        logger.info(f"Database engine initialized: {database_url}")
    return _engine


def execute_query(query: str, parameters: dict | None = None) -> list[dict]:
    """Execute a SQL query and return results as list of dictionaries."""
    engine = get_engine()
    try:
        with engine.connect() as connection:
            result = connection.execute(text(query), parameters or {})
            # Convert to list of dictionaries
            columns = result.keys()
            return [dict(zip(columns, row)) for row in result.fetchall()]
    except Exception as e:
        logger.error(f"Database query failed: {e}")
        raise