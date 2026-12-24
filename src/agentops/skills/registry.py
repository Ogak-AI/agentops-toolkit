"""Central registry so skills can be discovered, shared, and versioned."""

from __future__ import annotations

from typing import Dict, List, Type

from agentops.skills.base import Skill


class SkillRegistry:
    """Team-wide skill catalogue.

    In production this would be backed by a DB or package index.
    Here it is an in-process registry that other engineers can import.
    """

    def __init__(self) -> None:
        self._skills: Dict[str, Skill] = {}

    def register(self, skill: Skill) -> None:
        if skill.name in self._skills:
            raise ValueError(f"Skill already registered: {skill.name}")
        self._skills[skill.name] = skill

    def get(self, name: str) -> Skill:
        if name not in self._skills:
            raise KeyError(f"Unknown skill: {name}. Available: {list(self._skills)}")
        return self._skills[name]

    def list(self) -> List[str]:
        return sorted(self._skills.keys())

    def describe(self) -> List[Dict]:
        return [
            {
                "name": s.name,
                "description": s.description,
                "requires_context": s.requires_context,
                "input_schema": s.input_schema,
            }
            for s in self._skills.values()
        ]


# Global registry that the rest of the codebase and MCP tools use
registry = SkillRegistry()
