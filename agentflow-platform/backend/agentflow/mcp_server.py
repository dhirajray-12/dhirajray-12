"""Read-only MCP tool interface; the model cannot execute billing, privacy or logistics changes."""
from mcp.server.fastmcp import FastMCP
from .retrieval import bm25
from .graph import decision
mcp=FastMCP("AgentFlow support knowledge")
@mcp.tool()
def search_support_policies(query:str)->list[dict]:
    """Search fictional support policies; returns ranked evidence with citation IDs."""
    return bm25(query[:1200])
@mcp.tool()
def inspect_support_policy(query:str)->dict:
    """Return the trusted review route; never performs an external operation."""
    return decision(query[:1200],bm25(query[:1200]))
if __name__=="__main__":mcp.run(transport="stdio")
