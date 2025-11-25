"""
HTTP-based MCP client implementation for unified API service.

This module provides an HTTP client that connects to a unified MCP API service
instead of starting individual MCP server processes.
"""
import asyncio
import aiohttp
from typing import Any, Optional, List, Dict
from mcp.types import CallToolResult, TextContent, Tool
from pydantic import BaseModel

from mcpuniverse.common.logger import get_logger
from mcpuniverse.callbacks.base import (
    BaseCallback,
    CallbackMessage,
    MessageType,
    Status,
    Event,
    send_message
)


class HTTPMCPClient:
    """
    HTTP-based MCP client that connects to a unified API service.
    
    This client provides the same interface as MCPClient but uses HTTP API
    calls instead of stdio/SSE transport.
    """
    
    def __init__(
        self,
        name: str,
        api_base_url: str = "http://localhost:50009",
        permissions: Optional[List[Dict[str, str]]] = None
    ):
        """
        Initialize HTTP MCP client.
        
        Args:
            name (str): Client name for logging
            api_base_url (str): Base URL of the unified API service
            permissions (Optional[List[Dict[str, str]]]): Tool permissions (not implemented yet)
        """
        self._name = name
        self._api_base_url = api_base_url.rstrip('/')
        self._permissions = permissions
        self._logger = get_logger(self.__class__.__name__)
        self._project_id = ""
        self._session: Optional[aiohttp.ClientSession] = None
        self._tools_cache: Optional[List[Tool]] = None
        
    @property
    def id(self) -> str:
        """Get client ID."""
        return self._name
    
    @property
    def project_id(self) -> str:
        """Get project ID."""
        return self._project_id
    
    @project_id.setter
    def project_id(self, value: str):
        """Set project ID."""
        self._project_id = value
    
    async def _ensure_session(self):
        """Ensure aiohttp session is created."""
        if self._session is None:
            self._session = aiohttp.ClientSession()
    
    async def list_tools(self) -> List[Tool]:
        """
        Retrieve list of available tools from the API.
        
        Returns:
            List[Tool]: List of available tools
        """
        await self._ensure_session()
        
        try:
            async with self._session.get(f"{self._api_base_url}/get_tool") as response:
                response.raise_for_status()
                tools_data = await response.json()
                
                # Convert API response to Tool objects
                tools = []
                for tool_data in tools_data:
                    tool = Tool(
                        name=tool_data["name"],
                        description=tool_data.get("description", ""),
                        inputSchema=tool_data.get("input_schema", {})
                    )
                    tools.append(tool)
                
                self._tools_cache = tools
                self._logger.info(f"Loaded {len(tools)} tools from API")
                return tools
                
        except Exception as e:
            self._logger.error(f"Failed to list tools: {str(e)}")
            raise RuntimeError(f"Failed to list tools from API: {str(e)}")
    
    async def execute_tool(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
        retries: int = 5,
        delay: float = 1.0,
        callbacks: BaseCallback | List[BaseCallback] = None,
    ) -> CallToolResult:
        """
        Execute a tool via the HTTP API.
        
        Args:
            tool_name (str): Name of the tool to execute
            arguments (Dict[str, Any]): Tool arguments
            retries (int): Number of retry attempts
            delay (float): Delay between retries in seconds
            callbacks: Callbacks for recording status
            
        Returns:
            CallToolResult: Tool execution result
        """
        await self._ensure_session()
        
        send_message(callbacks, message=CallbackMessage(
            source=self.id, type=MessageType.EVENT, data=Event.BEFORE_CALL,
            metadata={"method": "execute_tool"}, project_id=self._project_id))
        send_message(callbacks, message=CallbackMessage(
            source=self.id, type=MessageType.STATUS, data=Status.RUNNING,
            project_id=self._project_id))
        
        attempt = 0
        while attempt < retries:
            try:
                self._logger.info(f"Executing {tool_name}...")
                
                async with self._session.post(
                    f"{self._api_base_url}/call_tool/{tool_name}",
                    json=arguments,
                    headers={"Content-Type": "application/json"}
                ) as response:
                    response.raise_for_status()
                    result_data = await response.json()
                    
                    # Convert API response to CallToolResult
                    if result_data.get("status"):
                        result_text = str(result_data.get("result", ""))
                        result = CallToolResult(
                            content=[TextContent(type="text", text=result_text)]
                        )
                    else:
                        error_msg = result_data.get("error", "Unknown error")
                        result = CallToolResult(
                            content=[TextContent(type="text", text=f"Error: {error_msg}")]
                        )
                    
                    send_message(callbacks, message=CallbackMessage(
                        source=self.id, type=MessageType.RESPONSE,
                        data=result.model_dump(mode="json") if isinstance(result, BaseModel) else result,
                        project_id=self._project_id))
                    send_message(callbacks, message=CallbackMessage(
                        source=self.id, type=MessageType.EVENT, data=Event.AFTER_CALL,
                        metadata={"method": "execute_tool"}, project_id=self._project_id))
                    send_message(callbacks, message=CallbackMessage(
                        source=self.id, type=MessageType.STATUS, data=Status.SUCCEEDED,
                        project_id=self._project_id))
                    
                    return result
                    
            except Exception as e:
                attempt += 1
                self._logger.warning(
                    f"Failed to execute tool: {str(e)}. Attempt {attempt} of {retries}"
                )
                if attempt < retries:
                    self._logger.info(f"Retrying in {delay} seconds...")
                    await asyncio.sleep(delay)
                else:
                    self._logger.error("Max retries reached")
                    send_message(callbacks, message=CallbackMessage(
                        source=self.id, type=MessageType.ERROR, data=str(e),
                        project_id=self._project_id))
                    send_message(callbacks, message=CallbackMessage(
                        source=self.id, type=MessageType.EVENT, data=Event.AFTER_CALL,
                        metadata={"method": "execute_tool"}, project_id=self._project_id))
                    send_message(callbacks, message=CallbackMessage(
                        source=self.id, type=MessageType.STATUS, data=Status.FAILED,
                        project_id=self._project_id))
                    raise e
        
        raise RuntimeError(f"Failed to execute tool {tool_name} after {retries} attempts")
    
    async def cleanup(self):
        """Clean up resources."""
        if self._session:
            await self._session.close()
            self._session = None
        self._logger.info(f"HTTP MCP client {self._name} cleaned up")

