"""Catch unclear or incomplete specs before an agent starts work."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class TicketSpec(BaseModel):
    """Minimal structured ticket that agents (and humans) can reason about."""

    title: str
    goal: str
    acceptance_criteria: List[str] = Field(min_length=1)
    client_id: Optional[str] = None
    constraints: List[str] = Field(default_factory=list)
    out_of_scope: List[str] = Field(default_factory=list)


@dataclass
class SpecIssue:
    field: str
    message: str
    severity: str = "error"


class SpecValidator:
    """Turns vague tickets into concrete failure modes we can fix."""

    def validate(self, raw: Dict[str, Any]) -> List[SpecIssue]:
        issues: List[SpecIssue] = []

        if not raw.get("title") or len(str(raw["title"]).strip()) < 5:
            issues.append(SpecIssue("title", "Title is missing or too short"))

        if not raw.get("goal") or len(str(raw["goal"]).strip()) < 15:
            issues.append(
                SpecIssue(
                    "goal",
                    "Goal is too vague – write a clear outcome sentence",
                )
            )

        criteria = raw.get("acceptance_criteria") or []
        if not criteria:
            issues.append(
                SpecIssue(
                    "acceptance_criteria",
                    "At least one acceptance criterion is required",
                )
            )
        else:
            for i, c in enumerate(criteria):
                if not str(c).strip() or len(str(c).strip()) < 8:
                    issues.append(
                        SpecIssue(
                            f"acceptance_criteria[{i}]",
                            "Criterion is empty or too vague",
                        )
                    )

        # Soft warnings that still surface the "unclear specs" class of failure
        if not raw.get("constraints"):
            issues.append(
                SpecIssue(
                    "constraints",
                    "No constraints listed – agents may invent unsafe defaults",
                    severity="warning",
                )
            )

        return issues

    def is_ready(self, raw: Dict[str, Any]) -> bool:
        issues = self.validate(raw)
        return all(i.severity != "error" for i in issues)
