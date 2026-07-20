"""LangGraph-based agent for UP Police Data Analyst Agent."""
from __future__ import annotations

import logging
from typing import Dict, Any, Optional, List
from datetime import datetime

from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages

from src.state import AgentState
from src.database import get_engine
from src.query_engine import QueryEngine
from src.logging import AuditLogger
from src.llm.client import LLMClient
from src.prompts import load_prompt

logger = logging.getLogger(__name__)


class UPPoliceDataAnalystAgent:
    """LangGraph-based agent for processing FIR-related natural language queries."""

    def __init__(self):
        self.engine = get_engine()
        self.query_engine = QueryEngine(self.engine)
        self.audit_logger = AuditLogger(self.engine)
        self.llm_client = LLMClient()
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph state machine."""
        workflow = StateGraph(AgentState)

        # Add nodes
        workflow.add_node("receive_query", self._receive_query)
        workflow.add_node("check_context", self._check_context)
        workflow.add_node("ask_clarification", self._ask_clarification)
        workflow.add_node("generate_sql", self._generate_sql)
        workflow.add_node("validate_sql", self._validate_sql)
        workflow.add_node("execute_sql", self._execute_sql)
        workflow.add_node("process_results", self._process_results)
        workflow.add_node("generate_visualization", self._generate_visualization)
        workflow.add_node("format_response", self._format_response)
        workflow.add_node("log_audit", self._log_audit)
        workflow.add_node("handle_error", self._handle_error)

        # Set entry point
        workflow.set_entry_point("receive_query")

        # Add edges
        workflow.add_edge("receive_query", "check_context")
        workflow.add_conditional_edges(
            "check_context",
            self._should_ask_clarification,
            {
                "ask_clarification": "ask_clarification",
                "generate_sql": "generate_sql",
            },
        )
        workflow.add_edge("ask_clarification", "receive_query")  # Loop back for clarification
        workflow.add_edge("generate_sql", "validate_sql")
        workflow.add_conditional_edges(
            "validate_sql",
            self._should_retry_sql,
            {
                "retry": "generate_sql",
                "execute": "execute_sql",
            },
        )
        workflow.add_conditional_edges(
            "execute_sql",
            self._should_retry_execution,
            {
                "retry": "generate_sql",
                "process": "process_results",
                "error": "handle_error",
            },
        )
        workflow.add_edge("process_results", "generate_visualization")
        workflow.add_conditional_edges(
            "generate_visualization",
            self._should_format_response,
            {
                "format": "format_response",
                "skip": "format_response",
            },
        )
        workflow.add_edge("format_response", "log_audit")
        workflow.add_edge("log_audit", END)
        workflow.add_edge("handle_error", END)

        return workflow.compile()

    def _receive_query(self, state: AgentState) -> AgentState:
        """Receive user query and initialize state."""
        logger.info("Received user query: %s", state.get("user_query", ""))
        return {
            **state,
            "messages": [{"role": "user", "content": state.get("user_query", "")}],
            "query_start_time": datetime.utcnow(),
            "retry_count": 0,
            "max_retries": 3,
        }

    def _check_context(self, state: AgentState) -> AgentState:
        """Check if we have enough context or need clarification."""
        user_query = state.get("user_query", "").lower().strip()
        
        # Simple heuristic for clarification need
        clarification_triggers = [
            "suspect", "case", "incident", "crime", "fir", 
            "when", "where", "who", "what", "how many"
        ]
        
        # If query is very short or ambiguous, ask for clarification
        if len(user_query.split()) < 3 or not any(trigger in user_query for trigger in clarification_triggers):
            return {
                **state,
                "needs_clarification": True,
                "clarification_question": "Could you please provide more details about what you're looking for? For example, are you looking for information about a specific suspect, incident, date range, or location?"
            }
        
        return {
            **state,
            "needs_clarification": False,
        }

    def _ask_clarification(self, state: AgentState) -> AgentState:
        """Ask clarifying questions."""
        question = state.get("clarification_question", "Could you please clarify your query? Please provide more details.")
        return {
            **state,
            "messages": state.get("messages", []) + [{"role": "assistant", "content": question}],
            "needs_clarification": False,  # Reset after asking
        }

    def _generate_sql(self, state: AgentState) -> AgentState:
        """Generate SQL query from natural language using LLM."""
        try:
            user_query = state.get("user_query", "")
            case_file = state.get("case_file", {})
            
            # Apply case file filters to the query if needed
            enhanced_query = user_query
            if case_file.get("date_range"):
                enhanced_query += f" within date range {case_file['date_range']}"
            if case_file.get("location"):
                enhanced_query += f" in {case_file['location']}"
            
            system_prompt = load_prompt("sql_generation")
            user_prompt = f"""Convert this natural language query to SQL for a police FIR database:
            
            Query: {enhanced_query}
            
            Case context: {case_file}
            
            Generate a SQL query that:
            1. Answers the user's question
            2. Uses appropriate FIR table schema (assume FIR table with columns: FIR_NO, DATE_OCC, TIME_OCC, AREA_NAME, CRIME_NO, Victim_Age, Victim_Sex, Victim_Descent, Premise_Code, Weapon_Used_Code, Status, Status_DESC, Crm_Cd, Crm_Cd_Desc, Mocodes, Premise_Desc, Weapon_Desc, Status_DESC, Crm_Cd_1, Crm_Cd_2, Crm_Cd_3, Crm_Cd_4, Address, Cross_Street, Lat, Lon, LAT, LON)
            3. Includes appropriate WHERE clauses for filters
            4. Limits results to prevent overload (TOP 100)
            5. Is safe and prevents data exfiltration
            
            Return only the SQL query, no explanations."""
            
            response = self.llm_client.complete(
                system=system_prompt,
                user=user_prompt,
                max_tokens=500,
                temperature=0.1
            )
            
            sql_query = response.strip()
            
            return {
                **state,
                "sql_query": sql_query,
                "query_error": None,
            }
        except Exception as e:
            logger.error(f"SQL generation failed: {e}")
            return {
                **state,
                "query_error": f"Failed to generate SQL: {str(e)}",
            }

    def _validate_sql(self, state: AgentState) -> AgentState:
        """Validate SQL query for safety and correctness."""
        sql_query = state.get("sql_query", "")
        
        if not sql_query:
            return {
                **state,
                "query_error": "No SQL query generated",
            }
        
        # Basic safety checks
        sql_upper = sql_query.upper().strip()
        
        # Prevent dangerous operations
        forbidden_keywords = ['DROP', 'DELETE', 'UPDATE', 'INSERT', 'ALTER', 'CREATE', 'EXEC', 'EXECUTE', 'TRUNCATE', 'MERGE']
        for keyword in forbidden_keywords:
            if keyword in sql_upper:
                return {
                    **state,
                    "query_error": f"SQL contains forbidden keyword: {keyword}",
                }
        
        # Must be a SELECT statement
        if not sql_upper.startswith('SELECT'):
            return {
                **state,
                "query_error": "Only SELECT queries are allowed",
            }
        
        # Ensure LIMIT/TOP clause exists for safety
        if 'TOP' not in sql_upper and 'LIMIT' not in sql_upper:
            # Add TOP 100 if not present
            if sql_upper.strip().endswith(';'):
                sql_query = sql_query.rstrip(';') + ' TOP 100;'
            else:
                sql_query = sql_query + ' TOP 100'
            
            return {
                **state,
                "sql_query": sql_query,
            }
        
        return {
            **state,
            "query_error": None,
        }

    def _execute_sql(self, state: AgentState) -> AgentState:
        """Execute SQL query against the database."""
        sql_query = state.get("sql_query", "")
        
        if not sql_query:
            return {
                **state,
                "query_error": "No SQL query to execute",
            }
        
        try:
            # Increment retry count
            retry_count = state.get("retry_count", 0) + 1
            
            results = self.query_engine.execute_query(sql_query)
            
            return {
                **state,
                "query_results": results,
                "query_error": None,
                "retry_count": retry_count,
                "query_end_time": datetime.utcnow(),
            }
        except Exception as e:
            logger.error(f"SQL execution failed: {e}")
            retry_count = state.get("retry_count", 0) + 1
            
            return {
                **state,
                "query_error": f"Query execution failed: {str(e)}",
                "retry_count": retry_count,
            }

    def _process_results(self, state: AgentState) -> AgentState:
        """Process and format query results."""
        results = state.get("query_results", [])
        
        # Basic processing - in a real implementation, this would do more sophisticated processing
        processed_results = []
        for row in results:
            # Convert any non-serializable objects
            processed_row = {}
            for key, value in row.items():
                if hasattr(value, 'isoformat'):  # datetime objects
                    processed_row[key] = value.isoformat()
                else:
                    processed_row[key] = value
            processed_results.append(processed_row)
        
        # Determine if visualization is needed based on data characteristics
        needs_viz = False
        needs_export = False
        
        if len(processed_results) > 0:
            # Simple heuristic: if we have numeric columns and more than 3 rows, suggest visualization
            numeric_columns = 0
            for row in processed_results[:3]:  # Check first 3 rows
                for value in row.values():
                    if isinstance(value, (int, float)) and not isinstance(value, bool):
                        numeric_columns += 1
                        break
                if numeric_columns >= 2:
                    break
            
            if numeric_columns >= 2 and len(processed_results) > 3:
                needs_viz = True
            
            # Suggest export for larger result sets
            if len(processed_results) > 10:
                needs_export = True
        
        return {
            **state,
            "processed_results": processed_results,
            "needs_visualization": needs_viz,
            "needs_export": needs_export,
        }

    def _generate_visualization(self, state: AgentState) -> AgentState:
        """Generate visualization data if needed."""
        if not state.get("needs_visualization"):
            return {
                **state,
                "visualization_data": None,
            }
        
        # In a real implementation, this would generate actual visualization data
        # For now, we'll return a placeholder
        results = state.get("processed_results", [])
        
        # Simple chart data preparation
        viz_data = {
            "type": "bar_chart",
            "title": "Query Results Visualization",
            "data": {
                "labels": [str(i) for i in range(min(len(results), 10))],
                "datasets": [{
                    "label": "Record Count",
                    "data": [1] * min(len(results), 10),  # Placeholder data
                }]
            }
        }
        
        return {
            **state,
            "visualization_data": viz_data,
        }

    def _format_response(self, state: AgentState) -> AgentState:
        """Format the final response for the user."""
        query_error = state.get("query_error")
        if query_error:
            formatted_response = f"I encountered an error processing your query: {query_error}"
        else:
            results = state.get("processed_results", [])
            sql_query = state.get("sql_query", "")
            
            if not results:
                formatted_response = "I executed your query but found no matching records."
            else:
                count = len(results)
                formatted_response = f"I found {count} matching records. "
                
                if count == 1:
                    # Detailed single record view
                    record = results[0]
                    formatted_response += f"Here are the details: "
                    # Format key fields
                    key_fields = ['FIR_NO', 'DATE_OCC', 'TIME_OCC', 'AREA_NAME', 'Crm_Cd_Desc', 'Status_DESC']
                    details = []
                    for field in key_fields:
                        if field in record and record[field] is not None:
                            details.append(f"{field}: {record[field]}")
                    formatted_response += ", ".join(details[:3])  # Show first 3 details
                else:
                    # Summary view
                    formatted_response += f"Here's a summary of the first few records:"
                    
                # Add SQL query for transparency (in a real system, this might be optional)
                formatted_response += f"\n\nSQL Query: {sql_query}"
        
        return {
            **state,
            "formatted_response": formatted_response,
        }

    def _log_audit(self, state: AgentState) -> AgentState:
        """Log the query for audit purposes."""
        try:
            audit_entry = {
                "timestamp": datetime.utcnow().isoformat(),
                "session_id": state.get("session_id"),
                "user_query": state.get("user_query"),
                "sql_query": state.get("sql_query"),
                "results_count": len(state.get("processed_results", [])) if state.get("processed_results") else 0,
                "execution_time_ms": int((state.get("query_end_time", datetime.utcnow()) - state.get("query_start_time", datetime.utcnow())).total_seconds() * 1000) if state.get("query_start_time") and state.get("query_end_time") else 0,
                "query_error": state.get("query_error"),
                "retry_count": state.get("retry_count", 0),
            }
            
            self.audit_logger.log_query(audit_entry)
        except Exception as e:
            logger.error(f"Failed to log audit entry: {e}")
        
        return state

    def _handle_error(self, state: AgentState) -> AgentState:
        """Handle errors in the processing pipeline."""
        error_msg = state.get("query_error", "An unknown error occurred")
        formatted_response = f"I'm sorry, but I encountered an error while processing your request: {error_msg}"
        
        return {
            **state,
            "formatted_response": formatted_response,
        }

    # Conditional edge functions
    def _should_ask_clarification(self, state: AgentState) -> str:
        return "ask_clarification" if state.get("needs_clarification") else "generate_sql"

    def _should_retry_sql(self, state: AgentState) -> str:
        return "retry" if state.get("query_error") and state.get("retry_count", 0) < state.get("max_retries", 3) else "execute"

    def _should_retry_execution(self, state: AgentState) -> str:
        query_error = state.get("query_error")
        retry_count = state.get("retry_count", 0)
        max_retries = state.get("max_retries", 3)
        
        if query_error and retry_count < max_retries:
            return "retry"
        elif query_error:
            return "error"
        else:
            return "process"

    def _should_format_response(self, state: AgentState) -> str:
        # Always format response for now
        return "format"

    def process_query(self, user_query: str, session_id: str, case_file: dict = None) -> dict:
        """Process a user query and return the response."""
        initial_state: AgentState = {
            "user_query": user_query,
            "session_id": session_id,
            "case_file": case_file or {},
            "messages": [],
        }
        
        # Run the graph
        final_state = self.graph.invoke(initial_state)
        
        execution_time = 0
        if final_state.get("query_start_time") and final_state.get("query_end_time"):
            delta = final_state["query_end_time"] - final_state["query_start_time"]
            execution_time = delta.total_seconds()
        
        return {
            "response": final_state.get("formatted_response", "No response generated"),
            "sql_query": final_state.get("sql_query"),
            "results": final_state.get("processed_results", []),
            "visualization_data": final_state.get("visualization_data"),
            "execution_time": execution_time,
            "error": final_state.get("query_error"),
            "session_id": session_id,
        }