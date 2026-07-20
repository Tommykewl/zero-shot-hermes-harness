# Single Suspect Lookup

## What it does
Provides detailed profiles of individual suspects including personal information, criminal history, known associates, and associated incidents.

## Inputs
- Suspect identifier (name, ID, or other identifying information)
- Optional filters (date range, location, crime type)

## Outputs
- Structured suspect profile with:
  - Personal details (name, age, gender, known addresses)
  - Criminal history (past arrests, convictions, warrants)
  - Known associates and relationships
  - Associated incidents/incidents
  - Risk assessment indicators

## External Calls
- MsSQL database query for suspect information
- MsSQL database query for criminal history
- MsSQL database query for associates/associations
- MsSQL database query for associated incidents
- LLM (via OpenRouter) for natural language understanding and response formatting

## Error Cases
- Suspect not found: Returns helpful message with suggestions for alternative search terms
- Ambiguous suspect identification: Asks for clarification or provides list of possible matches
- Database query timeout: Retries with simplified query or limited scope
- Database connection error: Shows error message and logs for admin review

## Success Criteria
- Returns complete suspect profile in under 2 seconds for known suspects
- Handles ambiguous queries by asking for clarification
- All data sourced from secure MsSQL database with no data leaving secure network
- Query logged for audit trail