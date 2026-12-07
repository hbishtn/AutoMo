"""
MCP client — launches mcp_server.py as a subprocess and talks to it over
stdio using the real MCP protocol.
"""
import asyncio
from contextlib import AsyncExitStack

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def _call_tool_async(tool_name: str, arguments: dict) -> str:
    server_params = StdioServerParameters(
        command="python",
        args=["mcp_server.py"],
    )
    async with AsyncExitStack() as stack:
        read, write = await stack.enter_async_context(stdio_client(server_params))
        session = await stack.enter_async_context(ClientSession(read, write))
        await session.initialize()
        result = await session.call_tool(tool_name, arguments)
        return str(result.content)


def call_tool(tool_name: str, arguments: dict) -> str:
    """Sync wrapper — call an MCP tool by name with the given arguments."""
    return asyncio.run(_call_tool_async(tool_name, arguments))


def list_tools() -> list:
    async def _list():
        server_params = StdioServerParameters(command="python", args=["mcp_server.py"])
        async with AsyncExitStack() as stack:
            read, write = await stack.enter_async_context(stdio_client(server_params))
            session = await stack.enter_async_context(ClientSession(read, write))
            await session.initialize()
            tools = await session.list_tools()
            return tools.tools
    return asyncio.run(_list())