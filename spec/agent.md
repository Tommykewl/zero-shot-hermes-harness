# UP Police Data Analyst Agent - LangGraph Specification

## Agent Overview
The UP Police Data Analyst Agent is implemented as a LangGraph state machine that processes natural language queries about police data, translates them to SQL queries, executes them against an MsSQL database with connection pooling, and returns formatted results with optional visualizations.

## State Definition

```python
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
```

## Agent Graph Structure

```mermaid
graph TD
    A[Start] --> B[Receive User Query]
    B --> C{Check Context & Clarify?}
    C -->|Needs clarification| D[Ask Clarifying Questions]
    D --> E[Wait for Clarification]
    E --> B
    C -->|Clear enough| F[Generate SQL Query]
    F --> G{Validate SQL}
    G -->|Invalid| H[Retry with Variation]
    H --> F
    G -->|Valid| I[Execute SQL Query]
    I --> J{Query Successful?}
    J -->|No| H
    J -->|Yes| K[Process Results]
    K --> L{Needs Visualization?}
    L -->|Yes| M[Generate Visualization]
    L -->|No| N{Needs Export?}
    M --> N
    N -->|Yes| O[Prepare Export]
    N -->|No| P[Format Response]
    O --> P
    P --> Q[Log Query for Audit]
    Q --> R[Return Response]
    R --> S[End]
    
    style A fill:#f9f,stroke:#333
    style S fill:#9f9,stroke:#333
```

## Node Descriptions

### 1. Receive User Query
- Accepts user input from UI or API
- Adds message to conversation state
- Initializes or retrieves case file context
- Sets initial processing flags

### 2. Check Context & Clarify?
- Evaluates if the query is clear enough to generate SQL
- Checks case file context for existing filters/context
- Determines if clarification questions are needed
- Routes to clarification if needed, otherwise to SQL generation

### 3. Ask Clarifying Questions
- Generates clarifying questions based on query ambiguity
- Adds questions to conversation
- Waits for user response (loops back to Receive User Query)

### 4. Generate SQL Query
- Uses LLM (via OpenRouter) to convert natural language to SQL
- Applies case file filters and context
- Uses connection pooling for efficiency
- Applies security filters to prevent data exfiltration
- Adds query limits and timeouts for performance

### 5. Validate SQL
- Validates SQL syntax
- Checks against security policies (no data exfiltration)
- Verifies query will execute within performance limits (<2s)
- Checks against allowed tables/columns

### 6. Retry with Variation
- If SQL validation fails, generates alternative query
- Increments retry counter
- Applies different interpretation of user intent
- Maximum retry attempts configurable

### 7. Execute SQL Query
- Executes validated SQL against MsSQL database via connection pool
- Measures execution time for audit log
- Captures results or error
- Enforces data residency (no data leaves secure network)

### 8. Process Results
- Converts raw SQL results to structured format
- Applies any post-processing filters
- Prepares data for visualization/export if needed
- Checks result size limits

### 9. Generate Visualization
- Creates appropriate visualization based on data type and query intent
- Supports charts, maps, timelines, link analysis
- Uses Plotly/Matplotlib for development phase
- Prepares data for frontend rendering

### 10. Prepare Export
- Prepares data for PDF or Excel export
- Formats data appropriately for export format
- Prepares metadata for audit trail

### 11. Format Response
- Creates human-readable response from results
- Includes summary statistics and key findings
- Formats according to query type (suspect lookup, trend analysis, etc.)

### 12. Log Query for Audit
- Records query, execution time, results summary
- Logs user ID, session ID, timestamp
- Ensures compliance with audit requirements
- Stores in agent's PostgreSQL/SQLite database

### 13. Return Response
- Sends formatted response back to user
- Includes visualizations or export links if requested
- Updates conversation history

## Edges and Conditions

### Conditional Edges:
1. **Check Context & Clarify?** → Based on query clarity and context completeness
2. **Validate SQL** → Based on SQL validation results (valid/invalid)
3. **Query Successful?** → Based on SQL execution success/failure
4. **Needs Visualization?** → Based on query type and result data characteristics
5. **Needs Export?** → Based on user request or query type requiring export

### Ordinary Edges:
Most edges are straightforward transitions between processing steps.

## State Persistence

The agent state is persisted between interactions using:
- **Development**: SQLite database for session state, conversation history, and caching
- **Production**: PostgreSQL database for session state, conversation history, and caching

The case file persists across sessions until explicitly cleared by the user, allowing investigators to maintain context across multiple sessions for ongoing investigations.

## Security and Compliance Features

1. **Data Residency**: All database queries execute against the department's MsSQL database; no raw data leaves the secure network
2. **Query Logging**: All SQL queries, execution times, and result summaries are logged for audit
3. **Input Sanitization**: Natural language input is sanitized before SQL generation
4. **Query Validation**: Generated SQL is validated against security policies before execution
5. **Result Sanitization**: Output is filtered to prevent data leakage
6. **Connection Pooling**: Efficient database connections with proper cleanup

## Performance Optimizations

1. **Connection Pooling**: Efficient reuse of database connections
2. **Query Caching**: Frequent queries cached in SQLite/PostgreSQL
3. **Query Limits**: Automatic LIMIT clauses to prevent excessive result sets
4. **Timeout Protection**: Query execution timeouts to prevent long-running queries
5. **Result Pagination**: Large results are paginated for UI display

## Error Handling and Retry Logic

1. **SQL Validation Failures**: Automatically retry with alternative interpretations
2. **Execution Failures**: Retry with simplified queries or different approaches
3. **Timeout Errors**: Retry with more restrictive limits
4. **Clarification Loop**: If unclear after retries, ask user for clarification
5. **Maximum Retries**: Configurable maximum retry attempts before giving up

## Audit Trail

Each query execution logs:
- Timestamp and session ID
- Original user query
- Generated SQL query
- Execution time
- Number of results returned
- Any errors encountered
- User ID (if available)
- Query purpose/category (inferred from query)

This audit trail supports compliance requirements and oversight investigations.