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

class MCPSession:
    """Keeps ONE server connection alive across multiple tool calls,
    so state like set_project persists between calls."""

    def __init__(self):
        self._stack = None
        self._session = None
        self._loop = None

    async def _open(self):
        server_params = StdioServerParameters(command="python", args=["mcp_server.py"])
        self._stack = AsyncExitStack()
        read, write = await self._stack.enter_async_context(stdio_client(server_params))
        self._session = await self._stack.enter_async_context(ClientSession(read, write))
        await self._session.initialize()

    async def _close(self):
        if self._stack:
            await self._stack.aclose()

    async def _call(self, name, args):
        result = await self._session.call_tool(name, args)
        return str(result.content)

    async def _list(self):
        tools = await self._session.list_tools()
        return tools.tools


def run_session_task(coro_func):
    """coro_func(session: MCPSession) -> runs inside one open session."""
    async def _run():
        session = MCPSession()
        await session._open()
        try:
            return await coro_func(session)
        finally:
            await session._close()
    return asyncio.run(_run())