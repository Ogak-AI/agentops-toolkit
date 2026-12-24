from agentops.agents.whatsapp_setup import (
    TemplateRequest,
    WhatsAppSetupAgent,
    WhatsAppSetupRequest,
)


def test_happy_path():
    agent = WhatsAppSetupAgent()
    req = WhatsAppSetupRequest(
        client_id="happy_1",
        display_name="Happy Co",
        phone_number="+15550001111",
        templates=[
            TemplateRequest(
                name="order_shipped",
                category="UTILITY",
                language="en",
                body="Order {{1}} shipped.",
            )
        ],
        ticket={
            "title": "Onboard Happy Co",
            "goal": "Give Happy Co a WhatsApp channel and shipping template.",
            "acceptance_criteria": [
                "Channel status ACTIVE",
                "Template created",
            ],
            "constraints": ["dry_run"],
        },
    )
    result = agent.run(req)
    assert result.success, result.errors
    assert result.channel_id is not None
    assert len(result.template_ids) == 1


def test_blocks_without_ticket_when_required():
    # settings.agent.require_explicit_spec defaults to True
    agent = WhatsAppSetupAgent()
    req = WhatsAppSetupRequest(
        client_id="no_ticket",
        display_name="No Ticket Inc",
        phone_number="+15550002222",
        ticket=None,
    )
    result = agent.run(req)
    assert not result.success
    assert any("ticket" in e.lower() or "spec" in e.lower() for e in result.errors)
