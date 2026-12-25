from pydantic import BaseModel, Field

class AgentConfig(BaseModel):
    require_explicit_spec: bool = True
    min_context_score: float = 0.7
    enable_review_gate: bool = True

class Settings(BaseModel):
    agent: AgentConfig = Field(default_factory=AgentConfig)

settings = Settings()
