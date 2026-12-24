"""Simple workflow runner that other engineers can reuse.

Shows the ticket → decide → ship → observe loop in code.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional

from agentops.hooks.pre_flight import PreFlightGate
from agentops.observability import logger, metrics, span
from agentops.skills.base import Skill, SkillResult
from agentops.skills.registry import registry


class AgentWorkflow:
    """Ordered list of skill invocations with shared context and pre-flight."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.steps: List[Dict[str, Any]] = []
        self.preflight = PreFlightGate()
        self.context: Dict[str, Any] = {}

    def add_step(
        self,
        skill_name: str,
        inputs: Optional[Dict[str, Any]] = None,
        *,
        update_context_from: Optional[List[str]] = None,
    ) -> "AgentWorkflow":
        self.steps.append(
            {
                "skill": skill_name,
                "inputs": inputs or {},
                "update_context_from": update_context_from or [],
            }
        )
        return self

    def with_context(self, **kwargs: Any) -> "AgentWorkflow":
        self.context.update(kwargs)
        return self

    def run(
        self,
        ticket: Optional[Dict[str, Any]] = None,
        on_step: Optional[Callable[[str, SkillResult], None]] = None,
    ) -> Dict[str, Any]:
        with span("workflow.run", workflow=self.name):
            results: List[Dict[str, Any]] = []
            errors: List[str] = []

            for step in self.steps:
                skill_name = step["skill"]
                skill: Skill = registry.get(skill_name)

                report = self.preflight.run(skill, self.context, ticket)
                if not report.ok:
                    msg = f"Pre-flight blocked {skill_name}: {report.messages}"
                    errors.append(msg)
                    logger.warning("workflow.blocked", skill=skill_name, messages=report.messages)
                    break

                # Merge explicit inputs with context
                kwargs = {**self.context, **step["inputs"]}
                result = skill.run(**kwargs)

                if on_step:
                    on_step(skill_name, result)

                results.append(
                    {
                        "skill": skill_name,
                        "success": result.success,
                        "data": result.data,
                        "error": result.error,
                    }
                )

                if not result.success:
                    errors.append(result.error or f"{skill_name} failed")
                    break

                # Promote selected outputs into shared context
                for key in step["update_context_from"]:
                    if key in result.data:
                        self.context[key] = result.data[key]

            success = len(errors) == 0
            metrics.emit(
                "workflow.completed",
                workflow=self.name,
                success=str(success).lower(),
            )
            return {
                "workflow": self.name,
                "success": success,
                "results": results,
                "errors": errors,
                "final_context": dict(self.context),
            }
