# Suspect Profile

## What it does
Provides detailed profiles of suspects including criminal history, associates, known associates, and other relevant information for investigations.

## Inputs
- Suspect identifier (name, ID, or other known attributes)
- Optional filters (time period, location, crime type)

## Outputs
- Suspect demographics (name, age, gender, known addresses)
- Criminal history (past arrests, convictions, charges)
- Known associates (frequency of association, nature of relationship)
- Recent activity (last known location, recent incidents associated with)
- Risk assessment (if available in data)
- Summary of involvement in incidents (counts, types, dates)

## External Calls
- MsSQL database query for suspect information
- MsSQL database query for criminal history records
- MsSQL database query for associate relationships
- MsSQL database query for incident involvement
- LLM (via OpenRouter) for natural language understanding and response formatting

## Error Cases
- Suspect not found: Suggests checking spelling or providing additional identifiers
- Insufficient data for requested filters: Suggests expanding filters
- Query timeout: Retries with simplified query or limited scope
- Data inconsistency: Flags inconsistencies in the response and logs for data quality team

## Success Criteria
- Returns suspect profile in under 2 seconds for typical queries
- Handles requests for suspects by various identifiers (name, ID, etc.)
- All data sourced from secure MsSQL database with no data leaving secure network
- Query logged for audit trail