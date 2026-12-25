from __future__ import annotations
from typing import Any, Dict, List
from agentops.skills.base import Skill

class SkillRegistry:
    def __init__(self) -> None:
        self._skills: Dict[str, Skill] = {}

    def register(self, skill: Skill) -> None:
        self._skills[skill.name] = skill

    def get(self, name: str) -> Skill:
        if name not in self._skills:
            raise KeyError(f"Unknown skill: {name}. Available: {list(self._skills)}")
        return self._skills[name]

    def list(self) -> List[str]:
        return sorted(self._skills.keys())

    def describe(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": s.name,
                "description": s.description,
                "requires_context": s.requires_context,
                "input_schema": s.input_schema,
            }
            for s in self._skills.values()
        ]

registry = SkillRegistry()
