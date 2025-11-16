"""
An MCP server for Google search
"""
# pylint: disable=broad-exception-caught
import os
import json
from typing import List, Dict, Any

import httpx
import click
from mcp.server.fastmcp import FastMCP
from mcpuniverse.common.logger import get_logger

SERPER_API_BASE = "https://google.serper.dev/search"
API_KEY = os.environ.get("SERPER_API_KEY", os.environ.get("SERP_API_KEY", ""))


async def _search(
        query: str,
        location: str = "",
        _engine: str = "google",
        num_items: int = 20,
        timeout: float = 30
) -> List[Dict[str, Any]]:
    """
    Make a request to the Serper API (https://serper.dev).

    :param query: The search query string.
    :param location: The location bias for the search (optional; forwarded if provided).
    :param engine: Unused (kept for backward compatibility).
    :param num_items: The maximum number of results to return.
    :param timeout: The request timeout in seconds.
    """
    all_items = []
    if _engine is not None:
        pass

    # Serper supports returning multiple results in one call.
    num_to_request = min(max(int(num_items), 1), 100)
    payload = {
        "q": query,
        "num": num_to_request,
    }
    if location:
        payload["location"] = location

    headers = {
        "X-API-KEY": API_KEY,
        "Content-Type": "application/json",
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(
            SERPER_API_BASE,
            json=payload,
            headers=headers,
            timeout=timeout,
        )
        response.raise_for_status()
        results = response.json()
        organic = results.get("organic", []) or results.get("organic_results", [])
        for idx, result in enumerate(organic, start=1):
            all_items.append({
                "position": result.get("position", idx),
                "title": result.get("title"),
                "snippet": result.get("snippet"),
                "link": result.get("link"),
            })

    return all_items[:num_items]


def build_server(port: int) -> FastMCP:
    """
    Initializes the MCP server.

    :param port: Port for SSE.
    :return: The MCP server.
    """
    mcp = FastMCP("google_search", port=port)

    @mcp.tool()
    async def search(query: str) -> str:
        """
        A tool to execute the Google search and return the top results.

        Args:
            query: The search query string.
        """
        try:
            items = await _search(query=query)
            return "\n".join([json.dumps(item, ensure_ascii=False, indent=2) for item in items])
        except Exception as e:
            return json.dumps({"error": f"Search failed: {str(e)}"})

    return mcp


@click.command()
@click.option(
    "--transport",
    type=click.Choice(["stdio", "sse"]),
    default="stdio",
    help="Transport type",
)
@click.option("--port", default="8000", help="Port to listen on for SSE")
def main(transport: str, port: str):
    """
    Starts the initialized MCP server.

    :param port: Port for SSE.
    :param transport: The transport type, e.g., `stdio` or `sse`.
    """
    print(f"Starting the MCP server on port {port} with transport {transport}")
    assert transport.lower() in ["stdio", "sse"], \
        "Transport should be `stdio` or `sse`"
    logger = get_logger("Service:google_search")
    logger.info("Starting the MCP server")
    mcp = build_server(int(port))
    mcp.run(transport=transport.lower())
