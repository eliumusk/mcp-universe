#!/usr/bin/env node
/**
 * Test script to verify Node.js can access Google APIs through proxy
 */

const https = require('https');
const { HttpsProxyAgent } = require('https-proxy-agent');

// Check if proxy environment variables are set
console.log('Environment variables:');
console.log('HTTP_PROXY:', process.env.HTTP_PROXY || 'NOT SET');
console.log('HTTPS_PROXY:', process.env.HTTPS_PROXY || 'NOT SET');
console.log('');

// Test URL
const testUrl = 'https://maps.googleapis.com/maps/api/geocode/json?address=Tokyo&key=' + 
                (process.env.GOOGLE_MAPS_API_KEY || 'YOUR_API_KEY');

console.log('Testing connection to Google Maps API...');
console.log('URL:', testUrl.replace(/key=.*/, 'key=***'));
console.log('');

// Create proxy agent if proxy is configured
const proxyUrl = process.env.HTTPS_PROXY || process.env.HTTP_PROXY;
const agent = proxyUrl ? new HttpsProxyAgent(proxyUrl) : undefined;

if (agent) {
    console.log('Using proxy:', proxyUrl);
} else {
    console.log('No proxy configured, using direct connection');
}
console.log('');

// Make request
const startTime = Date.now();
https.get(testUrl, { agent, timeout: 10000 }, (res) => {
    const duration = Date.now() - startTime;
    console.log('✓ Connection successful!');
    console.log('Status:', res.statusCode);
    console.log('Duration:', duration + 'ms');
    console.log('');
    
    let data = '';
    res.on('data', (chunk) => {
        data += chunk;
    });
    
    res.on('end', () => {
        try {
            const json = JSON.parse(data);
            console.log('Response status:', json.status);
            if (json.results && json.results.length > 0) {
                console.log('Location found:', json.results[0].formatted_address);
            }
            console.log('');
            console.log('Test PASSED ✓');
        } catch (e) {
            console.log('Response:', data.substring(0, 200));
        }
    });
}).on('error', (err) => {
    const duration = Date.now() - startTime;
    console.log('✗ Connection failed!');
    console.log('Error:', err.message);
    console.log('Duration:', duration + 'ms');
    console.log('');
    console.log('Test FAILED ✗');
    process.exit(1);
}).on('timeout', () => {
    console.log('✗ Connection timeout!');
    console.log('Test FAILED ✗');
    process.exit(1);
});

