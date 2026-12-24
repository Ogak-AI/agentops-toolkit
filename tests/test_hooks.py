from agentops.hooks.context_checker import ContextChecker
from agentops.hooks.pre_flight import PreFlightGate
from agentops.hooks.spec_validator import SpecValidator
from agentops.skills.registry import registry


def test_context_checker_detects_missing_keys():
    skill = registry.get("provision_whatsapp_channel")
    checker = ContextChecker()
    gaps = checker.check(skill, {"client_id": "x"})  # missing business_verified
    assert len(gaps) == 1
    assert "business_verified" in gaps[0].missing_keys


def test_spec_validator_rejects_vague_ticket():
    validator = SpecValidator()
    issues = validator.validate({"title": "hi", "goal": "do stuff"})
    assert any(i.field == "acceptance_criteria" for i in issues)
    assert not validator.is_ready({"title": "hi", "goal": "do stuff"})


def test_spec_validator_accepts_good_ticket():
    validator = SpecValidator()
    ticket = {
        "title": "Onboard client WhatsApp",
        "goal": "Provision a channel and one utility template for the client.",
        "acceptance_criteria": ["Channel is ACTIVE", "Template is PENDING_REVIEW"],
        "constraints": ["dry_run"],
    }
    assert validator.is_ready(ticket)


def test_preflight_blocks_missing_context():
    gate = PreFlightGate()
    skill = registry.get("create_whatsapp_template")
    report = gate.run(
        skill,
        context={},  # empty
        ticket={
            "title": "Create template",
            "goal": "Create a utility template for order updates.",
            "acceptance_criteria": ["Template exists in PENDING_REVIEW"],
        },
    )
    assert not report.ok
    assert report.context_score < 1.0
