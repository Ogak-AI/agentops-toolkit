"""MCP tool definitions – the surface that LLM clients and other agents call.

These are pure functions that map cleanly onto the skills + agents we already have.
"""

from __future__ import annotations

from typing import Any, Dict, List

from agentops.agents.whatsapp_setup import (
    TemplateRequest,
    WhatsAppSetupAgent,
    WhatsAppSetupRequest,
)
from agentops.skills.registry import registry


def list_skills() -> List[Dict[str, Any]]:
    """Return the catalogue of shared skills."""
    return registry.describe()


def run_skill(name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
    """Invoke a registered skill by name."""
    skill = registry.get(name)
    result = skill.run(**arguments)
    return result.model_dump()


def setup_whatsapp_channel(
    client_id: str,
    display_name: str,
    phone_number: str,
    templates: List[Dict[str, str]] | None = None,
    ticket: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """High-level product action: provision channel + templates for a client."""
    agent = WhatsAppSetupAgent()
    req = WhatsAppSetupRequest(
        client_id=client_id,
        display_name=display_name,
        phone_number=phone_number,
        templates=[TemplateRequest(**t) for t in (templates or [])],
        ticket=ticket,
    )
    result = agent.run(req)
    return result.model_dump()


# Tool metadata used by the MCP server to advertise capabilities
TOOL_SPECS = [
    {
        "name": "list_skills",
        "description": "List all shared skills available to agents and engineers",
        "inputSchema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "run_skill",
        "description": "Run a named skill with the given arguments",
        "inputSchema": {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "arguments": {"type": "object"},
            },
            "required": ["name", "arguments"],
        },
    },
    {
        "name": "setup_whatsapp_channel",
        "description": (
            "Provision a WhatsApp channel and optional message templates "
            "for a client. Runs pre-flight checks and review gate."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "client_id": {"type": "string"},
                "display_name": {"type": "string"},
                "phone_number": {"type": "string"},
                "templates": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string"},
                            "category": {"type": "string"},
                            "language": {"type": "string"},
                            "body": {"type": "string"},
                        },
                        "required": ["name", "body"],
                    },
                },
                "ticket": {"type": "object"},
            },
            "required": ["client_id", "display_name", "phone_number"],
        },
    },
]
