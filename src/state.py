"""AgentState — the TypedDict flowing through the LangGraph agent."""
from __future__ import annotations

from typing import TypedDict, Annotated, List, Optional, Dict, Any
from langgraph.graph import add_messages
from datetime import datetime


class AgentState(TypedDict):
    # Conversation state
    messages: Annotated[List[dict], add_messages]

    # Investigation context
    case_file: Dict[str, Any]  # Persistent case file with filters, context, etc.
    session_id: str

    # Query processing
    user_query: str
    sql_query: Optional[str]
    query_results: Optional[List[Dict]]
    query_error: Optional[str]

    # Processing flags
    needs_visualization: bool
    needs_export: bool
    needs_clarification: bool

    # Audit and compliance
    audit_log: List[Dict[str, Any]]
    query_start_time: Optional[datetime]
    query_end_time: Optional[datetime]

    # Error handling
    retry_count: int
    max_retries: int
    last_error: Optional[str]

    # Response formatting
    formatted_response: Optional[str]
    visualization_data: Optional[Dict]
    export_data: Optional[Dict]