from mcp.server.fastmcp import FastMCP
from tools import identity, compute, networking, storage, containers

mcp = FastMCP(
    "oci",
    instructions=(
        "You have read access to Oracle Cloud Infrastructure resources. "
        "When a user asks about their cloud environment, start with get_tenancy or list_compartments "
        "to discover the compartment structure, then drill into specific services. "
        "Always include OCIDs in responses so users can act on them directly."
    ),
)

identity.register_tools(mcp)
compute.register_tools(mcp)
networking.register_tools(mcp)
storage.register_tools(mcp)
containers.register_tools(mcp)

if __name__ == "__main__":
    mcp.run()
