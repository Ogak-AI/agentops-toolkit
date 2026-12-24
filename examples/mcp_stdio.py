#!/usr/bin/env python3
"""Exercise the MCP server handler without a real transport."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agentops.mcp.server import MCPServer


def main() -> None:
    server = MCPServer()

    # 1. List tools
    resp = server.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}})
    print("=== tools/list ===")
    print(json.dumps(resp, indent=2))

    # 2. Call setup_whatsapp_channel
    ticket = {
        "title": "Onboard Beta Inc",
        "goal": "Give Beta Inc a working WhatsApp channel and one utility template.",
        "acceptance_criteria": [
            "Channel status is ACTIVE",
            "Template is created",
        ],
        "constraints": ["dry_run"],
    }
    call = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "params": {
            "name": "setup_whatsapp_channel",
            "arguments": {
                "client_id": "beta_7",
                "display_name": "Beta Support",
                "phone_number": "+15559876543",
                "templates": [
                    {
                        "name": "support_reply",
                        "category": "UTILITY",
                        "language": "en",
                        "body": "Thanks for contacting support. Ticket {{1}} is open.",
                    }
                ],
                "ticket": ticket,
            },
        },
    }
    resp2 = server.handle(call)
    print("\n=== tools/call setup_whatsapp_channel ===")
    print(json.dumps(resp2, indent=2))


if __name__ == "__main__":
    main()
