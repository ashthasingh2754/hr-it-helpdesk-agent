
import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


PROJECT_ROOT = Path(__file__).resolve().parents[2]

SERVER_PARAMS = StdioServerParameters(
    command=sys.executable,
    args=[
        "-m",
        "app.mcp_server.server",
    ],
    cwd=str(PROJECT_ROOT),
)

ALLOWED_TOOLS = {
    "get_my_leave_balance",
    "get_my_employee_information",
}


async def call_mcp_tool(tool_name: str) -> dict:
    """Connect to the MCP server and execute an approved tool."""

    if tool_name not in ALLOWED_TOOLS:
        return {
            "success": False,
            "message": "This MCP tool is not permitted.",
        }
    
    async with stdio_client(SERVER_PARAMS) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.call_tool(tool_name, arguments={})

            if result.isError:
                return {
                    "success": False,
                    "message": "MCP tool execution failed.",
                }

            for content in result.content:
                if content.type == "text":
                    import json
                    return json.loads(content.text)

            return {
                "success": False,
                "message": "No valid response received from MCP server.",
            }



def get_my_leave_balance() -> dict:
    """Get leave balances for the authenticated demo employee."""
    return asyncio.run(call_mcp_tool("get_my_leave_balance"))


def get_my_employee_information() -> dict:
    """Get basic information for the authenticated demo employee."""
    return asyncio.run(call_mcp_tool("get_my_employee_information"))
