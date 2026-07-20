# UP Police Data Analyst Agent Brief

## What the agent does and who uses it
The UP Police Data Analyst Agent is a conversational AI assistant designed for investigators and analysts in the Uttar Pradesh Police force. It enables investigators to query and analyze large volumes of police data from the department's MsSQL database through natural language conversations. The agent helps investigators perform complex data analysis tasks including suspect profiling, crime pattern analysis, temporal trend analysis, and link analysis without requiring SQL expertise or direct database access.

## Interaction model (session shape, memory, multi-item)
The agent maintains an ongoing investigation session that persists until a case is closed. It maintains a persistent case file that carries filters, context, and investigation state across turns and sessions. Each investigation session can span days or weeks as investigators work on a case. The agent supports hierarchical drilling - investigators can start with high-level summaries (e.g., crime statistics by district), drill down to specific incident details, and then access raw records when needed. The agent handles errors by automatically retrying with variations and showing attempted approaches when needed.

## Key capabilities (depth, outputs, proactive behaviours, edge-case handling, integrations)
The agent provides multi-level analysis capabilities including:
- Single suspect lookup with detailed profiles including criminal history, associates, and known associates
- Geospatial analysis showing crime hotspots, patrol patterns, and incident clustering
- Temporal analysis showing crime trends over time, seasonal patterns, and temporal correlations
- Link analysis showing connections between people, places, events, and evidence
- Interactive dashboards showing real-time crime statistics and trends
- Ranked lists of suspects with evidence scoring and linkage analysis
- Timeline reconstruction of events for specific cases or investigations
- Exportable reports in PDF and Excel formats for case files and reporting

The agent handles unclear queries by automatically retrying with variations and showing attempted approaches. It maintains strict data residency - no raw data leaves the department's secure network. All queries are logged for compliance and audit purposes.

## Hard constraints (scale, privacy, reliability)
- Query results must return in under 2 seconds for common queries
- No raw data leaves the department's secure network (all processing occurs within secure environment)
- Must work with existing MsSQL database without requiring schema changes
- Full audit trail of all queries run for compliance and oversight purposes
- Production-grade reliability with audit trail and access controls

## Stack + access model
- Stack: Python + FastAPI + LangGraph + SQLite (local dev), PostgreSQL (production)
- LLM Provider: OpenRouter (any model)
- Access Method: Direct connection with connection pooling to the MsSQL database for low latency and reduced load
- Access Model: Web UI (streamlit/gradio) or REST API accessible within the department's secure network

## Core path for Phase 1
Build a conversational agent that can accept natural language queries about FIR (First Information Report) records, translate them to efficient SQL queries with proper filtering and limits, execute them against the MsSQL database with connection pooling, and return formatted results with basic visualizations. The agent will maintain conversation context within a session and log all queries for audit purposes.