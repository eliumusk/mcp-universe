# Google Maps MCP Server 代理配置修复

## 问题描述

Google Maps MCP Server 在使用代理（Clash）时超时，无法访问 Google Maps API。

### 根本原因

1. `@modelcontextprotocol/server-google-maps` 是一个 Node.js 包，使用 `node-fetch` 进行 HTTP 请求
2. `node-fetch` 默认不支持 `HTTP_PROXY` 和 `HTTPS_PROXY` 环境变量
3. Node.js 进程需要使用 `global-agent` 包来全局拦截 HTTP/HTTPS 请求并通过代理转发

## 解决方案

### 1. 安装 global-agent

```bash
npm install -g global-agent
```

### 2. 修改配置文件

#### `.env` 文件
添加代理配置：
```bash
# Proxy settings (for Node.js MCP servers like google-maps)
HTTP_PROXY=http://127.0.0.1:5000
HTTPS_PROXY=http://127.0.0.1:5000
```

#### `mcpuniverse/mcp/configs/server_list.json`
修改 google-maps 配置，使用 `global-agent` 预加载：

```json
"google-maps": {
  "stdio": {
    "command": "bash",
    "args": [
      "-c",
      "NODE_PATH=$(npm root -g) GLOBAL_AGENT_ENVIRONMENT_VARIABLE_NAMESPACE='' NODE_OPTIONS='-r global-agent/bootstrap' npx -y @modelcontextprotocol/server-google-maps"
    ]
  },
  "env": {
    "GOOGLE_MAPS_API_KEY": "{{GOOGLE_MAPS_API_KEY}}",
    "HTTP_PROXY": "{{HTTP_PROXY}}",
    "HTTPS_PROXY": "{{HTTPS_PROXY}}",
    "GLOBAL_AGENT_HTTP_PROXY": "{{HTTP_PROXY}}",
    "GLOBAL_AGENT_HTTPS_PROXY": "{{HTTPS_PROXY}}",
    "GLOBAL_AGENT_NO_PROXY": "localhost,127.0.0.1",
    "GLOBAL_AGENT_FORCE_GLOBAL_AGENT": "true",
    "ROARR_LOG": "true"
  }
}
```

### 关键配置说明

1. **NODE_PATH=$(npm root -g)**: 设置 Node.js 模块搜索路径，使其能找到全局安装的 `global-agent`
2. **NODE_OPTIONS='-r global-agent/bootstrap'**: 在 Node.js 启动时预加载 `global-agent`
3. **GLOBAL_AGENT_ENVIRONMENT_VARIABLE_NAMESPACE=''**: 禁用环境变量命名空间，使 `global-agent` 直接读取 `HTTP_PROXY` 等变量
4. **GLOBAL_AGENT_FORCE_GLOBAL_AGENT='true'**: 强制使用全局代理
5. **ROARR_LOG='true'**: 启用调试日志（可选）

## 测试结果

```bash
# 测试 Johor Bahru
✓ Success!
Location: Johor Bahru, Johor, Malaysia
Coordinates: 1.4798575, 103.7642576

# 测试 Tokyo
✓ Success!
Location: Tokyo, Japan
Coordinates: 35.6764225, 139.650027
```

## 适用场景

此修复方案适用于所有需要通过代理访问外部 API 的 Node.js MCP servers，包括但不限于：
- google-maps
- slack
- filesystem (如果需要访问远程资源)
- 其他使用 `node-fetch` 或类似 HTTP 客户端的 npm 包

## 注意事项

1. 确保 Clash 或其他代理服务正在运行并监听配置的端口（如 5000）
2. 如果更换代理端口，需要同步更新 `.env` 文件中的 `HTTP_PROXY` 和 `HTTPS_PROXY`
3. `global-agent` 必须全局安装（`npm install -g global-agent`）
4. 如果遇到问题，可以通过设置 `ROARR_LOG=true` 查看详细的代理日志

## 相关文件

- `.env`: 代理配置
- `mcpuniverse/mcp/configs/server_list.json`: MCP server 配置
- `test_google_maps_proxy.py`: 测试脚本
- `test_nodejs_proxy.js`: Node.js 代理测试脚本

