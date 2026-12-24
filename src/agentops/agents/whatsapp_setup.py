"""WhatsApp setup agent – the AI side of the product.

Owns the full flow: load context → validate → provision channel →
create templates → emit observable results.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from agentops.agents.review_agent import ReviewAgent
from agentops.config import settings
from agentops.hooks.pre_flight import PreFlightGate
from agentops.observability import logger, metrics, span
from agentops.skills.registry import registry


class TemplateRequest(BaseModel):
    name: str
    category: str = "UTILITY"
    language: str = "en"
    body: str


class WhatsAppSetupRequest(BaseModel):
    client_id: str
    display_name: str
    phone_number: str
    templates: List[TemplateRequest] = Field(default_factory=list)
    ticket: Optional[Dict[str, Any]] = None


class WhatsAppSetupResult(BaseModel):
    success: bool
    channel_id: Optional[str] = None
    template_ids: List[str] = Field(default_factory=list)
    errors: List[str] = Field(default_factory=list)
    preflight_messages: List[str] = Field(default_factory=list)


class WhatsAppSetupAgent:
    """End-to-end agent for client WhatsApp onboarding."""

    def __init__(self) -> None:
        self.preflight = PreFlightGate()
        self.reviewer = ReviewAgent()

    def run(self, request: WhatsAppSetupRequest) -> WhatsAppSetupResult:
        with span("whatsapp_setup.run", client_id=request.client_id):
            result = WhatsAppSetupResult(success=False)

            # 1. Load context (skill)
            fetch = registry.get("fetch_client_context")
            ctx_result = fetch.run(client_id=request.client_id)
            if not ctx_result.success:
                result.errors.append(ctx_result.error or "context fetch failed")
                metrics.emit("whatsapp_setup.failed", reason="context")
                return result

            context = ctx_result.data

            # 2. Build the plan the review agent will scrutinise
            plan = {
                "steps": [
                    {"skill": "provision_whatsapp_channel"},
                    *[
                        {"skill": "create_whatsapp_template", "template": t.name}
                        for t in request.templates
                    ],
                ]
            }

            # 3. Review gate (optional but recommended)
            if settings.agent.enable_review_gate:
                review = self.reviewer.review_plan(plan, context)
                if not review.approved:
                    result.errors.extend(
                        f"{f.category}: {f.message}" for f in review.findings
                    )
                    metrics.emit("whatsapp_setup.failed", reason="review")
                    return result

            # 4. Pre-flight on the provisioning skill
            provision_skill = registry.get("provision_whatsapp_channel")
            report = self.preflight.run(
                provision_skill,
                context,
                ticket=request.ticket,
            )
            result.preflight_messages = report.messages
            if not report.ok:
                result.errors.extend(report.messages)
                metrics.emit("whatsapp_setup.failed", reason="preflight")
                return result

            # 5. Provision channel
            channel_result = provision_skill.run(
                client_id=request.client_id,
                display_name=request.display_name,
                phone_number=request.phone_number,
            )
            if not channel_result.success:
                result.errors.append(channel_result.error or "provision failed")
                return result

            result.channel_id = channel_result.data["channel_id"]

            # 6. Create templates
            template_skill = registry.get("create_whatsapp_template")
            for tpl in request.templates:
                # Ensure context still satisfies the skill
                tpl_report = self.preflight.run(template_skill, context, request.ticket)
                if not tpl_report.ok:
                    result.errors.extend(tpl_report.messages)
                    continue

                tpl_result = template_skill.run(
                    name=tpl.name,
                    category=tpl.category,
                    language=tpl.language,
                    body=tpl.body,
                    client_id=request.client_id,
                )
                if tpl_result.success:
                    result.template_ids.append(tpl_result.data["template_id"])
                else:
                    result.errors.append(tpl_result.error or "template failed")

            result.success = result.channel_id is not None and not result.errors
            if result.success:
                metrics.emit("whatsapp_setup.succeeded")
                logger.info(
                    "whatsapp_setup.succeeded",
                    client_id=request.client_id,
                    channel_id=result.channel_id,
                    templates=len(result.template_ids),
                )
            else:
                metrics.emit("whatsapp_setup.failed", reason="partial")

            return result
