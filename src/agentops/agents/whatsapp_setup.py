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
    def __init__(self) -> None:
        self.preflight = PreFlightGate()
        self.reviewer = ReviewAgent()

    def run(self, request: WhatsAppSetupRequest) -> WhatsAppSetupResult:
        with span("whatsapp_setup.run", client_id=request.client_id):
            result = WhatsAppSetupResult(success=False)
            ctx = registry.get("fetch_client_context").run(client_id=request.client_id)
            if not ctx.success:
                result.errors.append(ctx.error or "context fetch failed")
                return result
            context = ctx.data
            plan = {
                "steps": [{"skill": "provision_whatsapp_channel"}]
                + [{"skill": "create_whatsapp_template"} for _ in request.templates]
            }
            if settings.agent.enable_review_gate:
                review = self.reviewer.review_plan(plan, context)
                if not review.approved:
                    result.errors.extend(f"{f.category}: {f.message}" for f in review.findings)
                    return result
            provision = registry.get("provision_whatsapp_channel")
            report = self.preflight.run(provision, context, ticket=request.ticket)
            result.preflight_messages = report.messages
            if not report.ok:
                result.errors.extend(report.messages)
                return result
            ch = provision.run(
                client_id=request.client_id,
                display_name=request.display_name,
                phone_number=request.phone_number,
            )
            if not ch.success:
                result.errors.append(ch.error or "provision failed")
                return result
            result.channel_id = ch.data["channel_id"]
            tpl_skill = registry.get("create_whatsapp_template")
            for tpl in request.templates:
                tr = tpl_skill.run(
                    name=tpl.name, category=tpl.category, language=tpl.language,
                    body=tpl.body, client_id=request.client_id,
                )
                if tr.success:
                    result.template_ids.append(tr.data["template_id"])
                else:
                    result.errors.append(tr.error or "template failed")
            result.success = result.channel_id is not None and not result.errors
            if result.success:
                metrics.emit("whatsapp_setup.succeeded")
                logger.info("whatsapp_setup.succeeded", client_id=request.client_id,
                            channel_id=result.channel_id, templates=len(result.template_ids))
            return result
