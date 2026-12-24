"""Skill definition – the unit other engineers share and reuse every day."""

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
    """A reusable capability that an agent (or human) can invoke.

    Skills are deliberately small, well-documented, and side-effect aware
    so that review agents and hooks can reason about them.
    """

    name: str
    description: str
    # Explicit inputs/outputs make specs clearer and reduce "unclear specs" failures
    input_schema: Dict[str, Any] = {}
    output_schema: Dict[str, Any] = {}
    requires_context: list[str] = []  # keys that must be present in runtime context

    @abstractmethod
    def run(self, **kwargs: Any) -> SkillResult:
        ...

    def validate_inputs(self, **kwargs: Any) -> Optional[str]:
        """Return error message if inputs are invalid, else None."""
        missing = [k for k in self.input_schema if k not in kwargs]
        if missing:
            return f"Missing required inputs: {missing}"
        return None
