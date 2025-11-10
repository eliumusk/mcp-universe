#!/usr/bin/env python3
"""
Test script to verify Google Maps MCP server works with proxy settings.
"""
import asyncio
import sys
from mcpuniverse.mcp.manager import MCPManager


async def test_google_maps():
    """Test Google Maps geocoding with proxy."""
    print("Testing Google Maps MCP server with proxy settings...")
    print("=" * 60)
    
    manager = MCPManager()
    
    try:
        # Test geocoding
        print("\n1. Testing maps_geocode for 'Johor Bahru'...")
        result = await manager.execute(
            server_name="google-maps",
            tool_name="maps_geocode",
            arguments={"address": "Johor Bahru"},
            transport="stdio"
        )
        
        print("✓ Success!")
        print(f"Result: {result.content[0].text[:200]}...")
        
        # Test another location
        print("\n2. Testing maps_geocode for 'Tokyo, Japan'...")
        result = await manager.execute(
            server_name="google-maps",
            tool_name="maps_geocode",
            arguments={"address": "Tokyo, Japan"},
            transport="stdio"
        )
        
        print("✓ Success!")
        print(f"Result: {result.content[0].text[:200]}...")
        
        print("\n" + "=" * 60)
        print("All tests passed! ✓")
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        print("\n" + "=" * 60)
        print("Test failed! ✗")
        return False


if __name__ == "__main__":
    success = asyncio.run(test_google_maps())
    sys.exit(0 if success else 1)

