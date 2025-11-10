#!/usr/bin/env node
/**
 * Wrapper script for @modelcontextprotocol/server-google-maps that adds proxy support.
 *
 * This script uses global-agent to enable proxy support for all HTTP/HTTPS requests.
 * Install global-agent first: npm install -g global-agent
 *
 * This script must be run with: node -r global-agent/bootstrap wrapper.js
 * Or set NODE_OPTIONS=-r global-agent/bootstrap
 */

// Setup global proxy agent if proxy environment variables are set
const proxyUrl = process.env.HTTPS_PROXY || process.env.HTTP_PROXY;

if (proxyUrl) {
    console.error(`[Proxy Wrapper] Configuring proxy: ${proxyUrl}`);

    // Set GLOBAL_AGENT environment variables
    process.env.GLOBAL_AGENT_HTTP_PROXY = proxyUrl;
    process.env.GLOBAL_AGENT_HTTPS_PROXY = proxyUrl;
    process.env.GLOBAL_AGENT_NO_PROXY = 'localhost,127.0.0.1';

    // Use global-agent to enable proxy support for all HTTP/HTTPS requests
    try {
        // Try different ways to load global-agent
        let globalAgent;
        try {
            globalAgent = require('global-agent');
        } catch (e1) {
            // Try loading from global node_modules
            const path = require('path');
            const globalNodeModules = require('child_process')
                .execSync('npm root -g')
                .toString()
                .trim();
            globalAgent = require(path.join(globalNodeModules, 'global-agent'));
        }

        globalAgent.bootstrap();
        console.error('[Proxy Wrapper] Global proxy agent configured successfully');
    } catch (e) {
        console.error('[Proxy Wrapper] Error loading global-agent:', e.message);
        console.error('[Proxy Wrapper] Please run: npm install -g global-agent');
        process.exit(1);
    }
} else {
    console.error('[Proxy Wrapper] No proxy configured (HTTP_PROXY/HTTPS_PROXY not set)');
}

// Now execute npx in the same process using execSync with stdio: 'inherit'
const { execSync } = require('child_process');

try {
    execSync('npx -y @modelcontextprotocol/server-google-maps', {
        stdio: 'inherit',
        env: process.env
    });
} catch (e) {
    console.error('[Proxy Wrapper] Error running server:', e.message);
    process.exit(e.status || 1);
}

