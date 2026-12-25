from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, List
from agentops.skills.base import Skill

@dataclass
class ContextGap:
    skill_name: str
    missing_keys: List[str]
    severity: str = "error"

class ContextChecker:
    def check(self, skill: Skill, context: Dict[str, Any]) -> List[ContextGap]:
        missing = sorted(set(skill.requires_context) - set(context.keys()))
        return [ContextGap(skill_name=skill.name, missing_keys=missing)] if missing else []

    def score(self, skill: Skill, context: Dict[str, Any]) -> float:
        if not skill.requires_context:
            return 1.0
        present = sum(1 for k in skill.requires_context if k in context)
        return present / len(skill.requires_context)
