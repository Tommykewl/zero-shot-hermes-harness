"""Query engine for executing SQL queries against MsSQL database with connection pooling."""
from __future__ import annotations

import logging
from typing import List, Dict, Any
from sqlalchemy import text
from sqlalchemy.engine import Engine, Result
from src.database import get_engine

logger = logging.getLogger(__name__)


class QueryEngine:
    """Handles SQL query execution with connection pooling."""
    
    def __init__(self, engine: Engine):
        self.engine = engine
    
    def execute_query(self, sql: str) -> List[Dict[str, Any]]:
        """
        Execute a SQL query and return results as a list of dictionaries.
        
        Args:
            sql: The SQL query to execute
            
        Returns:
            List of dictionaries representing the query results
            
        Raises:
            Exception: If query execution fails
        """
        try:
            with self.engine.connect() as connection:
                # Use text() to properly handle the SQL string
                result: Result = connection.execute(text(sql))
                
                # Convert to list of dictionaries
                rows = []
                for row in result:
                    # Convert Row to dict, handling different SQLAlchemy versions
                    if hasattr(row, '_mapping'):
                        # SQLAlchemy 1.4+
                        row_dict = dict(row._mapping)
                    else:
                        # Fallback for older versions
                        row_dict = dict(zip(result.keys(), row))
                    
                    # Convert any non-serializable objects
                    processed_row = {}
                    for key, value in row_dict.items():
                        if hasattr(value, 'isoformat'):  # datetime objects
                            processed_row[key] = value.isoformat()
                        elif hasattr(value, 'decode'):  # bytes
                            processed_row[key] = value.decode('utf-8')
                        else:
                            processed_row[key] = value
                    rows.append(processed_row)
                
                logger.debug(f"Executed query, returned {len(rows)} rows")
                return rows
                
        except Exception as e:
            logger.error(f"Failed to execute query: {sql}")
            logger.error(f"Error: {str(e)}")
            raise
    
    def execute_query_with_params(self, sql: str, parameters: dict = None) -> List[Dict[str, Any]]:
        """
        Execute a parameterized SQL query.
        
        Args:
            sql: The SQL query with named parameters
            parameters: Dictionary of parameter values
            
        Returns:
            List of dictionaries representing the query results
        """
        if parameters is None:
            parameters = {}
            
        try:
            with self.engine.connect() as connection:
                result: Result = connection.execute(text(sql), parameters)
                
                rows = []
                for row in result:
                    if hasattr(row, '_mapping'):
                        row_dict = dict(row._mapping)
                    else:
                        row_dict = dict(zip(result.keys(), row))
                    
                    processed_row = {}
                    for key, value in row_dict.items():
                        if hasattr(value, 'isoformat'):
                            processed_row[key] = value.isoformat()
                        elif hasattr(value, 'decode'):
                            processed_row[key] = value.decode('utf-8')
                        else:
                            processed_row[key] = value
                    rows.append(processed_row)
                
                logger.debug(f"Executed parameterized query, returned {len(rows)} rows")
                return rows
                
        except Exception as e:
            logger.error(f"Failed to execute parameterized query: {sql}")
            logger.error(f"Error: {str(e)}")
            raise
    
    def test_connection(self) -> bool:
        """
        Test the database connection.
        
        Returns:
            True if connection is successful, False otherwise
        """
        try:
            with self.engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            return True
        except Exception as e:
            logger.error(f"Database connection test failed: {str(e)}")
            return False