"""Agent API endpoints for the UP Police Data Analyst Agent."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from src.agent import UPPoliceDataAnalystAgent
from src.api._common import ok, api_error

router = APIRouter(prefix="/agent", tags=["agent"])

# Global agent instance
_agent_instance: UPPoliceDataAnalystAgent | None = None


def get_agent() -> UPPoliceDataAnalystAgent:
    """Get or create the agent instance."""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = UPPoliceDataAnalystAgent()
    return _agent_instance


class QueryRequest(BaseModel):
    """Request model for agent queries."""
    query: str = Field(..., description="Natural language query about FIR data")
    session_id: str = Field(..., description="Unique session identifier for conversation continuity")
    case_file: Optional[Dict[str, Any]] = Field(
        default=None, 
        description="Optional case file context with filters and investigation state"
    )


class QueryResponse(BaseModel):
    """Response model for agent queries."""
    response: str = Field(..., description="Formatted response to the user's query")
    sql_query: Optional[str] = Field(None, description="Generated SQL query (for transparency)")
    results: list[dict] = Field(default_factory=list, description="Query results as list of dictionaries")
    visualization_data: Optional[dict] = Field(None, description="Data for visualizations if applicable")
    execution_time: float = Field(..., description="Query execution time in seconds")
    error: Optional[str] = Field(None, description="Error message if query failed")
    session_id: str = Field(..., description="Session identifier")


@router.post("/query", response_model=QueryResponse)
async def process_query(
    request: QueryRequest,
    agent: UPPoliceDataAnalystAgent = Depends(get_agent)
):
    """
    Process a natural language query about FIR data.
    
    This endpoint accepts natural language questions about police FIR records,
    converts them to SQL queries, executes them against the MsSQL database
    with connection pooling, and returns formatted results.
    """
    try:
        result = agent.process_query(
            user_request.query,
            user_request.session_id,
            user_request.case_file
        )
        
        return QueryResponse(
            response=result["response"],
            sql_query=result["sql_query"],
            results=result["results"],
            visualization_data=result["visualization_data"],
            execution_time=result["execution_time"],
            error=result["error"],
            session_id=result["session_id"]
        )
        
    except Exception as e:
        raise api_error(
            code="query_processing_failed",
            message=f"Failed to process query: {str(e)}",
            status_code=500
        )


@router.get("/health")
async def agent_health():
    """Health check endpoint for the agent service."""
    try:
        agent = get_agent()
        # Test database connection
        db_healthy = agent.query_engine.test_connection() if hasattr(agent, 'query_engine') else False
        
        return ok({
            "status": "healthy" if db_healthy else "degraded",
            "service": "UP Police Data Analyst Agent",
            "version": "1.0.0-phase1",
            "database_connection": "ok" if db_healthy else "failed"
        })
    except Exception as e:
        return ok({
            "status": "unhealthy",
            "service": "UP Police Data Analyst Agent",
            "error": str(e)
        })


@router.get("/session/{session_id}/history")
async def get_session_history(
    session_id: str,
    agent: UPPoliceDataAnalystAgent = Depends(get_agent)
):
    """Get conversation history for a session."""
    try:
        # This would typically come from a session store
        # For now, we'll return audit logs for the session
        audit_logger = get_audit_logger()
        logs = audit_logger.get_audit_logs(session_id=session_id, limit=50)
        
        return ok({
            "session_id": session_id,
            "history": logs,
            "count": len(logs)
        })
    except Exception as e:
        raise api_error(
            code="history_retrieval_failed",
            message=f"Failed to retrieve session history: {str(e)}",
            status_code=500
        )