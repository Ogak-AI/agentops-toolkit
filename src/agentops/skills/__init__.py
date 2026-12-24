"""Concrete skills that the team can share."""

from __future__ import annotations

from typing import Any

from agentops.skills.base import Skill, SkillResult
from agentops.skills.registry import registry


class CreateWhatsAppTemplateSkill(Skill):
    name = "create_whatsapp_template"
    description = (
        "Create a WhatsApp message template for a client. "
        "Requires clear category, language, and body components."
    )
    input_schema = {
        "name": "str",
        "category": "str",  # MARKETING | UTILITY | AUTHENTICATION
        "language": "str",
        "body": "str",
        "client_id": "str",
    }
    requires_context = ["client_id", "waba_id"]

    def run(self, **kwargs: Any) -> SkillResult:
        err = self.validate_inputs(**kwargs)
        if err:
            return SkillResult(success=False, error=err)

        # In production: call WhatsApp Cloud API
        template_id = f"tpl_{kwargs['client_id']}_{kwargs['name']}"
        return SkillResult(
            success=True,
            data={
                "template_id": template_id,
                "status": "PENDING_REVIEW",
                "name": kwargs["name"],
                "category": kwargs["category"],
                "language": kwargs["language"],
            },
            metadata={"dry_run": True},
        )


class ProvisionWhatsAppChannelSkill(Skill):
    name = "provision_whatsapp_channel"
    description = (
        "Provision a WhatsApp channel (phone number + WABA link) for a client. "
        "Requires verified business details."
    )
    input_schema = {
        "client_id": "str",
        "display_name": "str",
        "phone_number": "str",
    }
    requires_context = ["client_id", "business_verified"]

    def run(self, **kwargs: Any) -> SkillResult:
        err = self.validate_inputs(**kwargs)
        if err:
            return SkillResult(success=False, error=err)

        channel_id = f"ch_{kwargs['client_id']}"
        return SkillResult(
            success=True,
            data={
                "channel_id": channel_id,
                "phone_number": kwargs["phone_number"],
                "display_name": kwargs["display_name"],
                "status": "ACTIVE",
            },
            metadata={"dry_run": True},
        )


class FetchClientContextSkill(Skill):
    name = "fetch_client_context"
    description = "Load the minimal context an agent needs before acting for a client."
    input_schema = {"client_id": "str"}
    requires_context = []

    def run(self, **kwargs: Any) -> SkillResult:
        err = self.validate_inputs(**kwargs)
        if err:
            return SkillResult(success=False, error=err)

        # Simulated lookup – in real life this hits the client service
        client_id = kwargs["client_id"]
        return SkillResult(
            success=True,
            data={
                "client_id": client_id,
                "waba_id": f"waba_{client_id}",
                "business_verified": True,
                "preferred_language": "en",
                "timezone": "UTC",
            },
        )


# Register the shared skills on import
registry.register(CreateWhatsAppTemplateSkill())
registry.register(ProvisionWhatsAppChannelSkill())
registry.register(FetchClientContextSkill())
