# UP Police Data Analyst Agent Architecture

## Capabilities

The UP Police Data Analyst Agent provides the following capabilities:

1. **Natural Language Querying**: Investigators can ask questions in plain English about police data (FIR records, suspect information, crime incidents, etc.) and receive accurate, formatted responses.

2. **Multi-level Analysis**:
   - Single suspect lookup with detailed profiles including criminal history, associates, and known associates
   - Geospatial analysis showing crime hotspots, patrol patterns, and incident clustering
   - Temporal analysis showing crime trends over time, seasonal patterns, and temporal correlations
   - Link analysis showing connections between people, places, events, and evidence
   - Interactive dashboards showing real-time crime statistics and trends
   - Ranked lists of suspects with evidence scoring and linkage analysis
   - Timeline reconstruction of events for specific cases or investigations
   - Exportable reports in PDF and Excel formats for case files and reporting

3. **Contextual Awareness**: The agent maintains an ongoing investigation session that persists until a case is closed. It maintains a persistent case file that carries filters, context, and investigation state across turns and sessions.

4. **Hierarchical Drilling**: Investigators can start with high-level summaries (e.g., crime statistics by district), drill down to specific incident details, and then access raw records when needed.

5. **Error Handling**: The agent handles errors by automatically retrying with variations and showing attempted approaches when needed.

6. **Compliance and Audit**: 
   - Strict data residency - no raw data leaves the department's secure network
   - All queries are logged for compliance and audit purposes
   - Full audit trail of all queries run for compliance and oversight purposes

7. **Performance**: Query results return in under 2 seconds for common queries.

## Stack

- **Language**: Python 3.11+
- **Framework**: 
  - FastAPI for the web API and REST endpoints
  - LangGraph for the agent orchestration and state management
  - SQLite for local development (agent state, conversation history, caching)
  - PostgreSQL for production (agent state, conversation history, caching)
- **LLM Provider**: OpenRouter (access to any model via their API)
- **Database Access**: 
  - Direct connection pooling to the existing MsSQL database (department's secure network)
  - No schema changes required to the existing MsSQL database
- **Frontend/UI Options** (for access method):
  - Web UI built with Streamlit or Gradio (running within the department's secure network)
  - REST API accessible within the department's secure network
- **Other Dependencies**:
  - SQLAlchemy for ORM and database abstraction
  - Python-dotenv for environment management
  - Pydantic for data validation
  - Pandas for data manipulation and analysis
  - Plotly/Matplotlib for basic visualizations (in development phase)
  - ReportLab or WeasyPrint for PDF export (future phase)
  - OpenPyXL for Excel export (future phase)

## Architecture Overview

The agent follows a layered architecture:

1. **Presentation Layer**: 
   - REST API endpoints (FastAPI)
   - Optional Web UI (Streamlit/Gradio)

2. **Application Layer**:
   - Agent orchestration (LangGraph)
   - Session management and state persistence
   - Query logging and audit trail
   - Error handling and retry mechanisms

3. **Data Access Layer**:
   - Connection pooling to MsSQL database
   - SQL query generation from natural language
   - Result formatting and visualization preparation
   - Caching layer (using SQLite/PostgreSQL for frequent queries)

4. **Infrastructure Layer**:
   - Environment configuration
   - Logging and monitoring
   - Security measures (ensuring no data leaves secure network)