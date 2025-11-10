#!/usr/bin/env python3
"""
Simple test for Google Maps MCP server.
"""
import asyncio
import json
from mcpuniverse.mcp.manager import MCPManager
from dotenv import load_dotenv

load_dotenv()

async def test_simple():
    """Simple test."""
    print("Testing Google Maps MCP server...")
    print("=" * 60)
    
    manager = MCPManager()
    client = await manager.build_client(server_name="google-maps", transport="stdio")
    
    try:
        print("\nListing available tools...")
        tools = await client.list_tools()
        print(f"Found {len(tools)} tools:")
        for tool in tools:
            print(f"  - {tool.name}")
        
        print("\nTesting maps_geocode with 'Tokyo'...")
        result = await client.execute_tool(
            tool_name="maps_geocode",
            arguments={"address": "Tokyo"},
            retries=2  # Reduce retries for faster testing
        )

        print("✓ Success!")
        content = result.content[0].text
        print(f"Raw response (first 500 chars): {content[:500]}")
        try:
            data = json.loads(content)
            print(f"Status: {data.get('status')}")
            if data.get('results'):
                print(f"Location: {data['results'][0].get('formatted_address')}")
        except json.JSONDecodeError:
            print("Could not parse JSON response")
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await client.cleanup()
        print("\n" + "=" * 60)

if __name__ == "__main__":
    asyncio.run(test_simple())

