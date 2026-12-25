from __future__ import annotations
from typing import Any, Dict, List
from agentops.agents.whatsapp_setup import TemplateRequest, WhatsAppSetupAgent, WhatsAppSetupRequest
from agentops.skills.registry import registry

def list_skills() -> List[Dict[str, Any]]:
    return registry.describe()

def run_skill(name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
    return registry.get(name).run(**arguments).model_dump()

def setup_whatsapp_channel(
    client_id: str, display_name: str, phone_number: str,
    templates: List[Dict[str, str]] | None = None,
    ticket: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    agent = WhatsAppSetupAgent()
    req = WhatsAppSetupRequest(
        client_id=client_id, display_name=display_name, phone_number=phone_number,
        templates=[TemplateRequest(**t) for t in (templates or [])], ticket=ticket,
    )
    return agent.run(req).model_dump()

TOOL_SPECS = [
    {"name": "list_skills", "description": "List shared skills", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "run_skill", "description": "Run a named skill", "inputSchema": {
        "type": "object",
        "properties": {"name": {"type": "string"}, "arguments": {"type": "object"}},
        "required": ["name", "arguments"],
    }},
    {"name": "setup_whatsapp_channel", "description": "Provision WhatsApp channel + templates",
     "inputSchema": {"type": "object", "properties": {
         "client_id": {"type": "string"}, "display_name": {"type": "string"},
         "phone_number": {"type": "string"}, "templates": {"type": "array"}, "ticket": {"type": "object"},
     }, "required": ["client_id", "display_name", "phone_number"]}},
]
