# Temporal Analysis

## What it does
Shows crime trends over time, seasonal patterns, and temporal correlations to help investigators understand when crimes occur and identify temporal patterns.

## Inputs
- Crime type (optional)
- Location (district, zone, or area - optional)
- Time period (specific date range or recurring pattern like "monthly", "yearly")
- Analysis type (trend, seasonal, correlation, periodicity)

## Outputs
- Time series visualization showing:
  - Crime counts over time (daily, weekly, monthly)
  - Seasonal patterns (monthly or daily patterns)
  - Trend lines and forecasting (if applicable)
  - Correlation with other variables (weather, events, etc.)
- Summary statistics (trend significance, peak times, seasonal indices)

## External Calls
- MsSQL database query for timestamped incident data
- LLM (via OpenRouter) for natural language understanding and response formatting
- Plotting library (Plotly/Matplotlib) for time series generation

## Error Cases
- Insufficient temporal data for requested period: Suggests expanding date range
- Invalid time period specification: Asks for clarification
- Query timeout: Retries with aggregated data (e.g., monthly instead of daily)
- Plotting library errors: Falls back to tabular representation of temporal data

## Success Criteria
- Returns temporal visualization in under 3 seconds for typical queries
- Handles requests for specific crime types, locations, and time periods
- All data sourced from secure MsSQL database with no data leaving secure network
- Query logged for audit trail