#!/bin/bash
# Test the @modelcontextprotocol/server-google-maps package directly

# Export environment variables
export $(grep -v '^#' .env | grep -v '^$' | xargs)

echo "=== Environment Variables ==="
echo "HTTP_PROXY: $HTTP_PROXY"
echo "HTTPS_PROXY: $HTTPS_PROXY"
echo "GOOGLE_MAPS_API_KEY: ${GOOGLE_MAPS_API_KEY:0:20}..."
echo ""

echo "=== Testing npm package directly ==="
echo "Starting @modelcontextprotocol/server-google-maps..."
echo ""

# Start the server and send a test request
# The server uses stdio, so we need to send MCP protocol messages
timeout 10 npx -y @modelcontextprotocol/server-google-maps <<EOF
{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "test", "version": "1.0"}}}
EOF

echo ""
echo "If you see 'Google Maps MCP Server running on stdio', the server started successfully."

