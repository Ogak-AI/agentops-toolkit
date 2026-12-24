"""Review agent – a second pair of eyes that other engineers can run on plans
and outputs. Catches the classes of failure we care about most.
"""

from __future__ import annotations

from typing import Any, Dict, List

from pydantic import BaseModel, Field

from agentops.observability import logger, metrics, span
from agentops.skills.registry import registry


class ReviewFinding(BaseModel):
    category: str  # missing_context | weak_check | unclear_spec | safety | other
    severity: str  # error | warning | info
    message: str
    suggestion: str = ""


class ReviewReport(BaseModel):
    approved: bool
    findings: List[ReviewFinding] = Field(default_factory=list)
    summary: str = ""


class ReviewAgent:
    """Lightweight, deterministic review agent.

    In production this would call an LLM with a tight rubric.
    Here we encode the same failure modes as pure logic so the
    demo is fully reproducible and testable.
    """

    def review_plan(
        self,
        plan: Dict[str, Any],
        context: Dict[str, Any] | None = None,
    ) -> ReviewReport:
        with span("review_agent.review_plan"):
            findings: List[ReviewFinding] = []
            context = context or {}

            steps = plan.get("steps") or []
            if not steps:
                findings.append(
                    ReviewFinding(
                        category="unclear_spec",
                        severity="error",
                        message="Plan has no steps",
                        suggestion="Break the work into ordered, named steps",
                    )
                )

            for i, step in enumerate(steps):
                skill_name = step.get("skill")
                if not skill_name:
                    findings.append(
                        ReviewFinding(
                            category="unclear_spec",
                            severity="error",
                            message=f"Step {i} has no skill",
                            suggestion="Every step must name a registered skill",
                        )
                    )
                    continue

                try:
                    skill = registry.get(skill_name)
                except KeyError:
                    findings.append(
                        ReviewFinding(
                            category="weak_check",
                            severity="error",
                            message=f"Unknown skill '{skill_name}'",
                            suggestion=f"Available: {registry.list()}",
                        )
                    )
                    continue

                # Missing context check
                missing = [
                    k for k in skill.requires_context if k not in context
                ]
                if missing:
                    findings.append(
                        ReviewFinding(
                            category="missing_context",
                            severity="error",
                            message=(
                                f"Skill '{skill_name}' needs context keys "
                                f"{missing} which are absent"
                            ),
                            suggestion=(
                                "Run fetch_client_context (or equivalent) "
                                "before this step"
                            ),
                        )
                    )

                # Side-effect safety
                if skill_name.startswith("provision_") and not context.get(
                    "business_verified"
                ):
                    findings.append(
                        ReviewFinding(
                            category="safety",
                            severity="error",
                            message=(
                                f"'{skill_name}' would run without "
                                "business_verified=True"
                            ),
                            suggestion="Add an explicit verification gate",
                        )
                    )

            errors = [f for f in findings if f.severity == "error"]
            approved = len(errors) == 0
            summary = (
                "Plan looks solid"
                if approved
                else f"{len(errors)} blocking finding(s)"
            )

            metrics.emit(
                "review.completed",
                approved=str(approved).lower(),
                findings=str(len(findings)),
            )
            logger.info(
                "review.completed",
                approved=approved,
                findings=len(findings),
            )

            return ReviewReport(
                approved=approved,
                findings=findings,
                summary=summary,
            )
