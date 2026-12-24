"""AgentOps Toolkit

Demonstrates end-to-end ownership of agent product work:
- Skills that the whole team can share
- Hooks that catch missing context / weak checks / unclear specs
- Review agents
- WhatsApp channel & template setup agents
- MCP server surface
"""

__version__ = "0.1.0"

from agentops.skills.registry import SkillRegistry
from agentops.workflow import AgentWorkflow
from agentops.agents.whatsapp_setup import WhatsAppSetupAgent
from agentops.agents.review_agent import ReviewAgent

__all__ = [
    "SkillRegistry",
    "AgentWorkflow",
    "WhatsAppSetupAgent",
    "ReviewAgent",
    "__version__",
]
