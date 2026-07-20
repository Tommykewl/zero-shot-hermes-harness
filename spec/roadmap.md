# Roadmap

## What This Agent Does
The UP Police Data Analyst Agent is a conversational AI assistant that enables investigators and analysts in the Uttar Pradesh Police force to query and analyze large volumes of police data from the department's MsSQL database through natural language conversations. It enables complex data analysis tasks including suspect profiling, crime pattern analysis, temporal trend analysis, and link analysis without requiring SQL expertise or direct database access.

## Who Uses It
The primary users are investigators, crime analysts, and intelligence officers in the Uttar Pradesh Police force. These users are responsible for investigating crimes, identifying suspects, analyzing crime patterns, and building cases. They use the agent to quickly get answers to data-driven questions that would otherwise require SQL expertise or reliance on overburdened data analysis teams.

## Core Problem Being Solved
This agent replaces the manual, time-consuming process of:
1. Writing complex SQL queries to extract police data
2. Waiting for data analysts to run queries and generate reports
3. Manually compiling data from multiple sources for investigations
4. Lacking real-time, interactive data exploration during active investigations

## Success Criteria
We know the agent is working when:
- [ ] Investigators can ask natural language questions about FIR data and get accurate responses in under 2 seconds
- [ ] All queries are logged for compliance and no raw data leaves the department's secure network
- [ ] Investigators can build and save investigation sessions that persist across multiple sessions
- [ ] The agent handles unclear queries by automatically retrying with variations and showing attempted approaches
- [ ] Users can export reports in PDF and Excel formats for case files

## What This Agent Does NOT Do (Out of Scope)
- Predictive policing or predictive analytics (focus is on descriptive/historical analysis)
- Direct modification or updating of police database records
- Integration with external data sources outside the department's secure network
- Real-time surveillance or live video feed analysis
- Replacement of human judgment in investigations (provides data insights only)

## Phases of Development

### Phase 1 — FIR Query Foundation
- **Goal:** Build a conversational agent that can accept natural language queries about FIR (First Information Report) records, translate them to efficient SQL queries with proper filtering and limits, execute them against the MsSQL database with connection pooling, and return formatted results with basic visualizations. The agent maintains conversation context within a session and logs all queries for audit purposes.
- **Independent slices (parallel build units):**
  - `slice-a` (backend) — Build the LangGraph agent with FastAPI API endpoint that handles FIR-related natural language queries, SQL translation, MsSQL execution with connection pooling, and result formatting; deps: none
  - `slice-b` (frontend) — Build a Streamlit web UI with chat interface for the FIR query agent, session management, and basic visualization display; deps: none
- **Key surfaces / files:**
  - Backend slice: `src/agent.py`, `src/api.py`, `src/database.py`, `src/query_engine.py`, `src/logging.py`, `src/state.py`
  - Frontend slice: `ui/app.py`, `ui/components/chat.py`, `ui/components/visualizations.py`, `ui/components/session.py`
- **Gate command:** `uv run pytest tests/test_phase1.py -v`
- **How the user tests it (handoff seed):** 
  1. Set up environment with `.env` file containing OpenRouter API key and MsSQL connection details
  2. Run `uv run python -m ui.app` to start the Streamlit UI
  3. In the UI, ask: "Show me FIR counts by district for January 2024"
  4. Expect: A formatted table or bar chart showing FIR counts per district for January 2024, returned in under 2 seconds
  5. Ask follow-up: "Show me the top 5 FIR types in Lucknow district"
  6. Expect: The agent maintains context from previous query and shows top FIR types for Lucknow
  7. Check that the query was logged (visible in admin panel or logs)
  8. Note: Visualization components are functional but styled as basic placeholders (clearly marked as stubs for enhancement in Phase 2)

### Phase 2 — Suspect Profiling & Link Analysis
- **Goal:** Extend the agent to handle suspect profiling requests (criminal history, associates, known associates) and basic link analysis between people, places, and events mentioned in FIR records.
- **Independent slices (parallel build units):**
  - `slice-a` (backend) — Extend the LangGraph agent with suspect profiling capabilities and link analysis algorithms; deps: Phase 1 backend
  - `slice-b` (frontend) — Enhance the UI with suspect profile display components and link visualization components; deps: Phase 1 frontend
- **Key surfaces / files:**
  - Backend slice: `src/suspect_profiler.py`, `src/link_analyzer.py`, updated `src/query_engine.py`
  - Frontend slice: `ui/components/suspect_profile.py`, `ui/components/link_visualization.py`
- **Gate command:** `uv run pytest tests/test_phase2.py -v`
- **How the user tests it (handoff seed):**
  1. Ask: "Show me the profile for suspect with ID SUSP-12345"
  2. Expect: Display of suspect details including name, age, known addresses, criminal history (if any), known associates
  3. Ask: "Show links between suspect SUSP-12345 and recent theft cases in Gorakhpur"
  4. Expect: Visualization showing connections between the suspect, locations, incidents, and potentially other persons
  5. Verify that all queries remain under 2 seconds and are logged appropriately

### Phase 3 — Temporal & Geospatial Analysis
- **Goal:** Add temporal analysis (crime trends over time, seasonal patterns) and geospatial analysis (crime hotspots, patrol patterns, incident clustering) capabilities.
- **Independent slices (parallel build units):**
  - `slice-a` (backend) — Implement temporal analysis functions and geospatial query capabilities; deps: Phase 2 backend
  - `slice-b` (frontend) — Add time-series charts, heatmaps, and cluster maps to the UI; deps: Phase 2 frontend
- **Key surfaces / files:**
  - Backend slice: `src/temporal_analyzer.py`, `src/geospatial_analyzer.py`, updated `src/query_engine.py`
  - Frontend slice: `ui/components/temporal_charts.py`, `ui/components/geospatial_maps.py`
- **Gate command:** `uv run pytest tests/test_phase3.py -v`
- **How the user tests it (handoff seed):**
  1. Ask: "Show me murder cases trend over the last 12 months"
  2. Expect: A line chart showing monthly murder counts with trend line
  3. Ask: "Show me crime hotspots in Kanpur for the last month"
  4. Expect: A heatmap overlay on a map of Kanpur showing incident density
  5. Ask: "Are there any crime clusters near schools in Varanasi?"
  6. Expect: Cluster analysis results displayed on a map with schools marked

### Phase 4 — Advanced Analysis & Reporting
- **Goal:** Implement ranked suspect lists with evidence scoring, timeline reconstruction for cases, and exportable reports in PDF and Excel formats.
- **Independent slices (parallel build units):**
  - `slice-a` (backend) — Add evidence scoring algorithms, timeline reconstruction engine, and report generation modules; deps: Phase 3 backend
  - `slice-b` (frontend) — Add suspect ranking UI, timeline visualization, and export buttons; deps: Phase 3 frontend
- **Key surfaces / files:**
  - Backend slice: `src/suspect_ranker.py`, `src/timeline_reconstructor.py`, `src/report_generator.py`
  - Frontend slice: `ui/components/suspect_ranking.py`, `ui/components/timeline_view.py`, `ui/components/export_buttons.py`
- **Gate command:** `uv run pytest tests/test_phase4.py -v`
- **How the user tests it (handoff seed):**
  1. Ask: "Rank suspects in the April 10th Lucknow robbery case by likelihood of involvement"
  2. Expect: A sorted list of suspects with evidence scores and contributing factors
  3. Ask: "Reconstruct the timeline of events for the Nirbhaya case investigation"
  4. Expect: A chronological timeline view of key events, evidence collection, and suspect actions
  4. Click "Export Report" button
  5. Expect: Download of a PDF report containing the current investigation view with charts, tables, and narrative

## Phase 5 — Production Hardening & Optimization
- **Goal:** Harden the system for production use with performance optimizations, enhanced security auditing, and connection pooling tuning for the department's MsSQL environment.
- **Independent slices (parallel build units):**
  - `slice-a` (backend) — Implement query caching, query optimization hints, connection pool tuning, and enhanced audit logging; deps: All previous backend slices
  - `slice-b` (frontend/ops) — Add production monitoring, health checks, and deployment automation; deps: All previous frontend slices
- **Key surfaces / files:**
  - Backend slice: `src/query_cache.py`, `src/query_optimizer.py`, `src/audit_enhancer.py`, `src/connection_pool.py`
  - Frontend/Ops slice: `deploy/docker-compose.prod.yml`, `monitoring/health_checks.py`, `scripts/deploy.sh`
- **Gate command:** `uv run pytest tests/test_phase5.py -v && ./scripts/deploy.sh --staging`
- **How the user tests it (handoff seed):**
  1. Deploy to staging environment mirroring production MsSQL setup
  2. Run a suite of 50 typical investigative queries and verify:
     - 95% return in under 2 seconds
     - 100% are logged in audit trail with no raw data exfiltration
     - System handles 10 concurrent users without degradation
  3. Test export functionality with large result sets (10K+ rows)
  4. Verify all security headers and network controls are in place

## Phase 6 — Expanded Data Sources & Advanced Features
- **Goal:** Expand beyond FIR records to incorporate other police databases (arrests, warrants, property records) and add advanced features like predictive hotspots (within compliance guidelines) and multi-language support.
- **Independent slices (parallel build units):**
  - `slice-a` (backend) — Add connectors for additional police databases, implement compliance-safe predictive features, add Hindi language support; deps: All previous backend slices
  - `slice-b` (frontend) — Add multi-language UI controls and integrated data source selectors; deps: All previous frontend slices
- **Key surfaces / files:**
  - Backend slice: `src/database_connectors.py`, `src/compliant_predictive.py`, `src/i18n.py`
  - Frontend slice: `ui/components/language_selector.py`, `ui/components/data_source_tabs.py`
- **Gate command:** `uv run pytest tests/test_phase6.py -v`
- **How the user tests it (handoff seed):**
  1. Ask: "Show me wanted persons matching the MO of recent burglaries in Allahabad"
  2. Expect: Results combining FIR data with warrants database
  3. Switch UI language to Hindi and ask the same question
  4. Expect: Same results with Hindi interface
  5. Ask: "Are there any emerging crime patterns in Gorakhpur I should be aware of?" (compliant predictive query)
  6. Expect: Statistical analysis of recent trends with appropriate disclaimers about predictive limitations