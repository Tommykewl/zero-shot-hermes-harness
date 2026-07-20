# Link Analysis

## What it does
Shows connections between people, places, events, and evidence to help investigators understand relationships and networks in criminal investigations.

## Inputs
- Starting entity (person, place, event, or evidence item)
- Relationship types to explore (associates, co-occurrences, evidence links, etc.)
- Depth of exploration (how many hops from the starting entity)
- Direction (undirected, outgoing, incoming)

## Outputs
- Network graph visualization showing:
  - Nodes (entities: people, places, events, evidence)
  - Edges (relationships between entities)
  - Node sizing/coloring by importance or relevance
  - Edge labeling by relationship type
- Summary statistics (number of connections, centrality measures, etc.)
- Path analysis between entities of interest

## External Calls
- MsSQL database query for entity relationships
- MsSQL database query for entity attributes
- LLM (via OpenRouter) for natural language understanding and response formatting
- Network analysis library (NetworkX) for graph analysis
- Plotting library (Plotly/Matplotlib) for network visualization

## Error Cases
- No connections found for starting entity: Suggests expanding search parameters
- Too many connections for visualization: Offers filtering or aggregation options
- Query timeout: Retries with limited depth or simplified relationship types
- Network analysis errors: Falls back to tabular representation of connections

## Success Criteria
- Returns network visualization in under 3 seconds for typical queries (up to 3 hops)
- Handles requests for specific entity types and relationship types
- All data sourced from secure MsSQL database with no data leaving secure network
- Query logged for audit trail