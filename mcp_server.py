"""Run over stdio; the trusted launcher supplies the authorized subject and credential."""
import os
from mcp.server.fastmcp import FastMCP

from amem_client import AmemClient
from amem_frameworks import register_mcp_tools

server = FastMCP("AlpRouter Amem")
client = AmemClient(os.environ["ALPROUTER_API_KEY"], os.environ["AMEM_SUBJECT_ID"],
                    os.getenv("AMEM_SUBJECT_KIND", "user"), os.getenv("ALPROUTER_BASE_URL", "https://alprouter.com/api/v1"))


register_mcp_tools(server, client, allow_write=os.environ.get("AMEM_MCP_WRITE_CONSENT") == "1")


if __name__ == "__main__":
    server.run(transport="stdio")
