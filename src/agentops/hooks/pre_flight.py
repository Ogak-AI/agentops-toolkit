"""Pre-flight gate that runs before any agent side-effect.

This is the practical place where we "find where agents fail
on our codebase and fix the cause".
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List

from agentops.config import settings
from agentops.hooks.context_checker import ContextChecker, ContextGap
from agentops.hooks.spec_validator import SpecIssue, SpecValidator
from agentops.observability import logger, metrics
from agentops.skills.base import Skill


@dataclass
class PreFlightReport:
    ok: bool
    context_score: float
    context_gaps: List[ContextGap] = field(default_factory=list)
    spec_issues: List[SpecIssue] = field(default_factory=list)
    messages: List[str] = field(default_factory=list)


class PreFlightGate:
    def __init__(self) -> None:
        self.context_checker = ContextChecker()
        self.spec_validator = SpecValidator()

    def run(
        self,
        skill: Skill,
        context: Dict[str, Any],
        ticket: Dict[str, Any] | None = None,
    ) -> PreFlightReport:
        report = PreFlightReport(ok=True, context_score=0.0)

        # 1. Spec quality
        if settings.agent.require_explicit_spec:
            if not ticket:
                report.ok = False
                report.messages.append("No ticket/spec provided – refusing to run")
                metrics.emit("preflight.blocked", reason="missing_spec")
            else:
                issues = self.spec_validator.validate(ticket)
                report.spec_issues = issues
                errors = [i for i in issues if i.severity == "error"]
                if errors:
                    report.ok = False
                    report.messages.append(
                        f"Spec has {len(errors)} blocking issue(s)"
                    )
                    metrics.emit("preflight.blocked", reason="bad_spec")

        # 2. Context completeness
        score = self.context_checker.score(skill, context)
        report.context_score = score
        gaps = self.context_checker.check(skill, context)
        report.context_gaps = gaps

        if score < settings.agent.min_context_score or gaps:
            report.ok = False
            report.messages.append(
                f"Context score {score:.2f} below threshold "
                f"{settings.agent.min_context_score}"
            )
            metrics.emit("preflight.blocked", reason="missing_context")

        if report.ok:
            metrics.emit("preflight.passed")
            logger.info(
                "preflight.passed",
                skill=skill.name,
                context_score=score,
            )
        else:
            logger.warning(
                "preflight.failed",
                skill=skill.name,
                messages=report.messages,
                gaps=[g.missing_keys for g in gaps],
            )

        return report
