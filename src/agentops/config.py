"""Central configuration – makes assumptions explicit and easy to change."""

from pydantic import BaseModel, Field
from typing import Optional


class WhatsAppConfig(BaseModel):
    """Mockable WhatsApp Business API settings."""
    api_base: str = "https://graph.facebook.com/v19.0"
    business_account_id: str = "demo-waba-123"
    access_token: Optional[str] = None  # In real life: from secrets manager
    dry_run: bool = True  # Safety default for demos


class AgentConfig(BaseModel):
    """Runtime behaviour for agents."""
    max_retries: int = 3
    require_explicit_spec: bool = True
    min_context_score: float = 0.7
    enable_review_gate: bool = True


class ObservabilityConfig(BaseModel):
    service_name: str = "agentops-toolkit"
    log_level: str = "INFO"
    emit_metrics: bool = True


class Settings(BaseModel):
    whatsapp: WhatsAppConfig = Field(default_factory=WhatsAppConfig)
    agent: AgentConfig = Field(default_factory=AgentConfig)
    observability: ObservabilityConfig = Field(default_factory=ObservabilityConfig)


# Singleton-style access for the demo
settings = Settings()
