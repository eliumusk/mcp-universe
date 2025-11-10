#!/usr/bin/env node
/**
 * Test if global-agent works with node-fetch
 */

// Setup proxy
const proxyUrl = process.env.HTTPS_PROXY || process.env.HTTP_PROXY || 'http://127.0.0.1:5000';
console.log('Proxy URL:', proxyUrl);

process.env.GLOBAL_AGENT_HTTP_PROXY = proxyUrl;
process.env.GLOBAL_AGENT_HTTPS_PROXY = proxyUrl;
process.env.GLOBAL_AGENT_NO_PROXY = 'localhost,127.0.0.1';

// Load global-agent
try {
    const path = require('path');
    const globalNodeModules = require('child_process')
        .execSync('npm root -g')
        .toString()
        .trim();
    const globalAgent = require(path.join(globalNodeModules, 'global-agent'));
    globalAgent.bootstrap();
    console.log('✓ Global agent loaded');
} catch (e) {
    console.error('✗ Error loading global-agent:', e.message);
    process.exit(1);
}

// Test with node-fetch
const fetch = require('node-fetch');
const testUrl = 'https://maps.googleapis.com/maps/api/geocode/json?address=Tokyo&key=' + 
                (process.env.GOOGLE_MAPS_API_KEY || 'test');

console.log('\nTesting fetch to Google Maps API...');
console.log('URL:', testUrl.replace(/key=.*/, 'key=***'));

const startTime = Date.now();
fetch(testUrl, { timeout: 10000 })
    .then(res => {
        const duration = Date.now() - startTime;
        console.log(`\n✓ Success! (${duration}ms)`);
        console.log('Status:', res.status);
        return res.json();
    })
    .then(data => {
        console.log('Response status:', data.status);
        if (data.results && data.results.length > 0) {
            console.log('Location:', data.results[0].formatted_address);
        }
        console.log('\nTest PASSED ✓');
    })
    .catch(err => {
        const duration = Date.now() - startTime;
        console.log(`\n✗ Failed! (${duration}ms)`);
        console.log('Error:', err.message);
        console.log('\nTest FAILED ✗');
        process.exit(1);
    });

