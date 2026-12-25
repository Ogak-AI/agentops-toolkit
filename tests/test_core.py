
from agentops.skills.registry import registry
from agentops.hooks.spec_validator import SpecValidator
from agentops.agents.whatsapp_setup import WhatsAppSetupAgent, WhatsAppSetupRequest, TemplateRequest
from agentops.agents.review_agent import ReviewAgent
from agentops.store import store

def test_skills():
    assert "fetch_client_context" in registry.list()

def test_ticket_and_whatsapp():
    t = store.create_ticket({
        "title": "Onboard test client WhatsApp",
        "goal": "Provision channel and template for test client end to end.",
        "acceptance_criteria": ["Channel ACTIVE", "Template created"],
        "constraints": ["dry_run"],
        "client_id": "t1",
        "requester": "PM",
    })
    assert t.id
    agent = WhatsAppSetupAgent()
    result = agent.run(WhatsAppSetupRequest(
        client_id="t1",
        display_name="Test",
        phone_number="+15550001111",
        templates=[TemplateRequest(name="hi", body="Hello {{1}}")],
        ticket=t.model_dump(),
    ))
    assert result.success, result.errors

def test_review_blocks():
    r = ReviewAgent().review_plan(
        {"steps": [{"skill": "provision_whatsapp_channel"}]},
        {"client_id": "x"},
    )
    assert not r.approved

def test_spec_validator():
    assert not SpecValidator().is_ready({"title": "x", "goal": "y"})
