from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field

class SkillResult(BaseModel):
    success: bool
    data: Dict[str, Any] = Field(default_factory=dict)
    error: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

class Skill(ABC):
    name: str
    description: str
    input_schema: Dict[str, Any] = {}
    requires_context: list[str] = []

    @abstractmethod
    def run(self, **kwargs: Any) -> SkillResult: ...

    def validate_inputs(self, **kwargs: Any) -> Optional[str]:
        missing = [k for k in self.input_schema if k not in kwargs]
        return f"Missing required inputs: {missing}" if missing else None
