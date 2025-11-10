#!/bin/bash
# Verification script for Google Maps MCP Server proxy fix

echo "=========================================="
echo "Google Maps MCP Server Proxy Fix Verification"
echo "=========================================="
echo ""

# Check if global-agent is installed
echo "1. Checking global-agent installation..."
if npm list -g global-agent &> /dev/null; then
    echo "   ✓ global-agent is installed"
else
    echo "   ✗ global-agent is NOT installed"
    echo "   Please run: npm install -g global-agent"
    exit 1
fi
echo ""

# Check if .env has proxy settings
echo "2. Checking .env proxy configuration..."
if grep -q "HTTP_PROXY=" .env && grep -q "HTTPS_PROXY=" .env; then
    HTTP_PROXY=$(grep "^HTTP_PROXY=" .env | cut -d'=' -f2)
    HTTPS_PROXY=$(grep "^HTTPS_PROXY=" .env | cut -d'=' -f2)
    echo "   ✓ Proxy configured:"
    echo "     HTTP_PROXY=$HTTP_PROXY"
    echo "     HTTPS_PROXY=$HTTPS_PROXY"
else
    echo "   ✗ Proxy NOT configured in .env"
    exit 1
fi
echo ""

# Check if proxy is accessible
echo "3. Checking proxy connectivity..."
PROXY_HOST=$(echo $HTTP_PROXY | sed 's|http://||' | cut -d':' -f1)
PROXY_PORT=$(echo $HTTP_PROXY | sed 's|http://||' | cut -d':' -f2)
if netstat -tuln 2>/dev/null | grep -q ":$PROXY_PORT"; then
    echo "   ✓ Proxy is listening on port $PROXY_PORT"
else
    echo "   ⚠ Warning: Proxy may not be running on port $PROXY_PORT"
fi
echo ""

# Run Python test
echo "4. Running Google Maps MCP Server test..."
source venv/bin/activate 2>/dev/null
if python test_google_maps_proxy.py 2>&1 | grep -q "All tests passed"; then
    echo "   ✓ All tests passed!"
else
    echo "   ✗ Tests failed"
    echo "   Run 'python test_google_maps_proxy.py' for details"
    exit 1
fi
echo ""

echo "=========================================="
echo "✓ Verification completed successfully!"
echo "=========================================="
echo ""
echo "Your Google Maps MCP Server is now configured to work with proxy."
echo "You can use it in your agents without timeout issues."

