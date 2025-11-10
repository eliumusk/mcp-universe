#!/usr/bin/env python3
"""
Debug script to check what environment variables are passed to MCP server.
"""
import os
import asyncio
from mcpuniverse.mcp.manager import MCPManager
from dotenv import load_dotenv

# Load .env file
load_dotenv()

async def debug_google_maps_config():
    """Debug Google Maps MCP server configuration."""
    print("Current process environment variables:")
    print(f"  HTTP_PROXY: {os.environ.get('HTTP_PROXY', 'NOT SET')}")
    print(f"  HTTPS_PROXY: {os.environ.get('HTTPS_PROXY', 'NOT SET')}")
    print(f"  GOOGLE_MAPS_API_KEY: {os.environ.get('GOOGLE_MAPS_API_KEY', 'NOT SET')[:20]}...")
    print()
    
    manager = MCPManager()
    
    # Get the google-maps server config
    if 'google-maps' in manager._server_configs:
        config = manager._server_configs['google-maps']
        print("Google Maps server configuration:")
        print(f"  Command: {config.stdio.command}")
        print(f"  Args: {config.stdio.args}")
        print(f"  Env variables in config:")
        for key, value in config.env.items():
            if 'KEY' in key:
                print(f"    {key}: {value[:20]}...")
            else:
                print(f"    {key}: {value}")
        print()
        
        # Try to build a client to see what actually gets passed
        print("Building MCP client...")
        try:
            client = await manager.build_client(server_name="google-maps", transport="stdio")
            print("✓ Client built successfully")
            
            if hasattr(client, '_server_params') and client._server_params:
                print("\nActual server parameters:")
                print(f"  Command: {client._server_params.get('command')}")
                print(f"  Args: {client._server_params.get('args')}")
                print(f"  Environment variables passed to server:")
                env = client._server_params.get('env', {})
                for key in ['HTTP_PROXY', 'HTTPS_PROXY', 'GOOGLE_MAPS_API_KEY']:
                    value = env.get(key, 'NOT SET')
                    if 'KEY' in key and value != 'NOT SET':
                        print(f"    {key}: {value[:20]}...")
                    else:
                        print(f"    {key}: {value}")
            
            await client.cleanup()
        except Exception as e:
            print(f"✗ Failed to build client: {e}")
    else:
        print("✗ google-maps server not found in configuration")

if __name__ == "__main__":
    asyncio.run(debug_google_maps_config())

