#!/bin/bash
# Test script to verify proxy settings work with Node.js

# Export environment variables from .env file
export $(grep -v '^#' .env | grep -v '^$' | xargs)

echo "=== Testing Proxy Configuration ==="
echo "HTTP_PROXY: $HTTP_PROXY"
echo "HTTPS_PROXY: $HTTPS_PROXY"
echo "GOOGLE_MAPS_API_KEY: ${GOOGLE_MAPS_API_KEY:0:20}..."
echo ""

# Run Node.js test
node test_nodejs_proxy.js

