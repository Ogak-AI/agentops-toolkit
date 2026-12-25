from __future__ import annotations
import json, sys
from typing import Any, Dict
from agentops.mcp import tools
from agentops.observability import logger, metrics

class MCPServer:
    def __init__(self) -> None:
        self.handlers = {"tools/list": self._list_tools, "tools/call": self._call_tool}

    def _list_tools(self, params: Dict[str, Any]) -> Dict[str, Any]:
        return {"tools": tools.TOOL_SPECS}

    def _call_tool(self, params: Dict[str, Any]) -> Dict[str, Any]:
        name, arguments = params.get("name"), params.get("arguments") or {}
        if name == "list_skills":
            return {"content": [{"type": "text", "text": json.dumps(tools.list_skills())}]}
        if name == "run_skill":
            return {"content": [{"type": "text", "text": json.dumps(
                tools.run_skill(arguments["name"], arguments.get("arguments", {})))}]}
        if name == "setup_whatsapp_channel":
            return {"content": [{"type": "text", "text": json.dumps(
                tools.setup_whatsapp_channel(**arguments))}]}
        raise ValueError(f"Unknown tool: {name}")

    def handle(self, request: Dict[str, Any]) -> Dict[str, Any]:
        method, req_id = request.get("method"), request.get("id")
        params = request.get("params") or {}
        try:
            result = self.handlers[method](params)
            metrics.emit("mcp.request", method=method, status="ok")
            return {"jsonrpc": "2.0", "id": req_id, "result": result}
        except Exception as exc:
            metrics.emit("mcp.request", method=str(method), status="error")
            logger.error("mcp.error", method=method, error=str(exc))
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32000, "message": str(exc)}}
