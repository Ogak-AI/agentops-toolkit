from __future__ import annotations
from typing import Any, Dict, List, Optional
from agentops.hooks.pre_flight import PreFlightGate
from agentops.observability import metrics, span
from agentops.skills.base import Skill
from agentops.skills.registry import registry

class AgentWorkflow:
    def __init__(self, name: str) -> None:
        self.name = name
        self.steps: List[Dict[str, Any]] = []
        self.preflight = PreFlightGate()
        self.context: Dict[str, Any] = {}

    def add_step(self, skill_name: str, inputs: Optional[Dict[str, Any]] = None,
                 *, update_context_from: Optional[List[str]] = None) -> "AgentWorkflow":
        self.steps.append({
            "skill": skill_name,
            "inputs": inputs or {},
            "update_context_from": update_context_from or [],
        })
        return self

    def with_context(self, **kwargs: Any) -> "AgentWorkflow":
        self.context.update(kwargs)
        return self

    def run(self, ticket: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        with span("workflow.run", workflow=self.name):
            results: List[Dict[str, Any]] = []
            errors: List[str] = []
            for step in self.steps:
                skill: Skill = registry.get(step["skill"])
                report = self.preflight.run(skill, self.context, ticket)
                if not report.ok:
                    errors.append(f"Pre-flight blocked {step['skill']}: {report.messages}")
                    break
                result = skill.run(**{**self.context, **step["inputs"]})
                results.append({
                    "skill": step["skill"], "success": result.success,
                    "data": result.data, "error": result.error,
                })
                if not result.success:
                    errors.append(result.error or f"{step['skill']} failed")
                    break
                for key in step["update_context_from"]:
                    if key in result.data:
                        self.context[key] = result.data[key]
            success = len(errors) == 0
            metrics.emit("workflow.completed", workflow=self.name, success=str(success).lower())
            return {
                "workflow": self.name, "success": success, "results": results,
                "errors": errors, "final_context": dict(self.context),
            }
