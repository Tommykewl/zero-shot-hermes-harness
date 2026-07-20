# Geospatial Analysis

## What it does
Shows crime hotspots, patrol patterns, and incident clustering on maps to help investigators understand geographical patterns in criminal activity.

## Inputs
- Geographic area (district, city, specific coordinates, or landmark)
- Time period (specific date, range, or relative time like "last month")
- Crime type or incident type (optional filter)
- Analysis type: hotspot detection, clustering, patrol pattern analysis, or incident density

## Outputs
- Interactive map showing:
  - Incident locations as points or heatmap
  - Statistical overlays for hotspot identification (Getis-Ord Gi*, Kernel Density)
  - Cluster boundaries and density contours
  - Patrol route overlays (if available)
  - Administrative boundaries (districts, police zones)
- Summary statistics:
  - Number of incidents in area
  - Hotspot statistics (count, intensity, significance)
  - Cluster information (number, size, density)
  - Temporal breakdown if applicable

## External Calls
- MsSQL database query for geocoded incident data
- MsSQL database query for patrol route data (if available)
- LLM (via OpenRouter) for natural language understanding and response formatting
- Geospatial library (GeoPandas, Shapely) for spatial analysis
- Plotting library (Plotly/folium) for map visualization

## Error Cases
- No geocoded data for requested area/time: Suggests expanding area or time period
- Invalid geographic specification: Asks for clarification (district name, coordinates, etc.)
- Query timeout: Retries with spatial aggregation or sampling
- Geospatial library errors: Falls back to point map without analysis overlays
- Missing patrol data: Shows incident data only with note about patrol data unavailability

## Success Criteria
- Returns map visualization in under 3 seconds for typical queries
- Handles requests for specific districts, cities, or coordinates
- All data sourced from secure MsSQL database with no data leaving secure network
- Query logged for audit trail