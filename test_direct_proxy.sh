#!/bin/bash
# Test if we can connect to Google Maps API through the proxy

export $(grep -v '^#' .env | grep -v '^$' | xargs)

echo "=== Testing Proxy Connection ==="
echo "Proxy: $HTTP_PROXY"
echo ""

echo "1. Testing with curl (should work):"
curl -x "$HTTP_PROXY" -s -o /dev/null -w "HTTP Status: %{http_code}, Time: %{time_total}s\n" \
    "https://maps.googleapis.com/maps/api/geocode/json?address=Tokyo&key=$GOOGLE_MAPS_API_KEY"
echo ""

echo "2. Testing proxy connectivity:"
curl -x "$HTTP_PROXY" -s -o /dev/null -w "HTTP Status: %{http_code}\n" "https://www.google.com"
echo ""

echo "3. Testing without proxy (should fail/timeout):"
timeout 5 curl -s -o /dev/null -w "HTTP Status: %{http_code}\n" "https://www.google.com" || echo "Timeout or failed (expected)"
echo ""

echo "4. Checking if Clash is listening on port 5000:"
netstat -tuln | grep ":5000" || echo "Port 5000 not listening!"

