"""Minimal MCP-style server.

If the official `mcp` package is installed we can wire it to the real
stdio transport. For the demo we provide a clean JSON-RPC-ish handler
that other engineers can call from tests or a thin CLI.
"""

from __future__ import annotations

import json
import sys
from typing import Any, Dict

from agentops.mcp import tools
from agentops.observability import logger, metrics


class MCPServer:
    """Dispatch table that mirrors what a real MCP server would expose."""

    def __init__(self) -> None:
        self.handlers = {
            "tools/list": self._list_tools,
            "tools/call": self._call_tool,
        }

    def _list_tools(self, params: Dict[str, Any]) -> Dict[str, Any]:
        return {"tools": tools.TOOL_SPECS}

    def _call_tool(self, params: Dict[str, Any]) -> Dict[str, Any]:
        name = params.get("name")
        arguments = params.get("arguments") or {}

        if name == "list_skills":
            return {"content": [{"type": "text", "text": json.dumps(tools.list_skills())}]}
        if name == "run_skill":
            result = tools.run_skill(arguments["name"], arguments.get("arguments", {}))
            return {"content": [{"type": "text", "text": json.dumps(result)}]}
        if name == "setup_whatsapp_channel":
            result = tools.setup_whatsapp_channel(**arguments)
            return {"content": [{"type": "text", "text": json.dumps(result)}]}

        raise ValueError(f"Unknown tool: {name}")

    def handle(self, request: Dict[str, Any]) -> Dict[str, Any]:
        method = request.get("method")
        req_id = request.get("id")
        params = request.get("params") or {}

        try:
            if method not in self.handlers:
                raise ValueError(f"Unknown method: {method}")
            result = self.handlers[method](params)
            metrics.emit("mcp.request", method=method, status="ok")
            return {"jsonrpc": "2.0", "id": req_id, "result": result}
        except Exception as exc:
            metrics.emit("mcp.request", method=str(method), status="error")
            logger.error("mcp.error", method=method, error=str(exc))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32000, "message": str(exc)},
            }

    def serve_stdio(self) -> None:
        """Read JSON-RPC requests from stdin, write responses to stdout."""
        logger.info("mcp.server.started", transport="stdio")
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                request = json.loads(line)
            except json.JSONDecodeError as exc:
                sys.stdout.write(
                    json.dumps(
                        {
                            "jsonrpc": "2.0",
                            "id": None,
                            "error": {"code": -32700, "message": str(exc)},
                        }
                    )
                    + "\n"
                )
                sys.stdout.flush()
                continue

            response = self.handle(request)
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()


def main() -> None:
    MCPServer().serve_stdio()


if __name__ == "__main__":
    main()
