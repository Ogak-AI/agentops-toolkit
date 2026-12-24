from agentops.skills.registry import registry


def test_skills_are_registered():
    names = registry.list()
    assert "create_whatsapp_template" in names
    assert "provision_whatsapp_channel" in names
    assert "fetch_client_context" in names


def test_fetch_client_context():
    skill = registry.get("fetch_client_context")
    result = skill.run(client_id="test_1")
    assert result.success
    assert result.data["client_id"] == "test_1"
    assert result.data["business_verified"] is True


def test_create_template_requires_inputs():
    skill = registry.get("create_whatsapp_template")
    result = skill.run()  # missing everything
    assert not result.success
    assert "Missing required inputs" in (result.error or "")
