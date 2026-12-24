"""Detect missing context – one of the top reasons agents fail."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Set

from agentops.skills.base import Skill


@dataclass
class ContextGap:
    skill_name: str
    missing_keys: List[str]
    severity: str = "error"  # error | warning


class ContextChecker:
    """Scores whether the runtime context is sufficient for a skill.

    This is the kind of weak-check / missing-context detection that
    should run *before* an agent spends tokens or makes side effects.
    """

    def check(self, skill: Skill, context: Dict[str, Any]) -> List[ContextGap]:
        gaps: List[ContextGap] = []
        present: Set[str] = set(context.keys())
        required = set(skill.requires_context)

        missing = sorted(required - present)
        if missing:
            gaps.append(
                ContextGap(
                    skill_name=skill.name,
                    missing_keys=missing,
                    severity="error",
                )
            )
        return gaps

    def score(self, skill: Skill, context: Dict[str, Any]) -> float:
        """0.0 – 1.0 completeness score."""
        if not skill.requires_context:
            return 1.0
        present = sum(1 for k in skill.requires_context if k in context)
        return present / len(skill.requires_context)
