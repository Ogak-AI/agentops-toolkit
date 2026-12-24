from agentops.mcp.server import MCPServer
from agentops.mcp.tools import list_skills, setup_whatsapp_channel


def test_list_skills_tool():
    skills = list_skills()
    assert isinstance(skills, list)
    assert any(s["name"] == "fetch_client_context" for s in skills)


def test_mcp_list_tools():
    server = MCPServer()
    resp = server.handle(
        {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
    )
    assert "result" in resp
    assert "tools" in resp["result"]
    assert len(resp["result"]["tools"]) >= 3


def test_mcp_setup_channel():
    server = MCPServer()
    resp = server.handle(
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {
                "name": "setup_whatsapp_channel",
                "arguments": {
                    "client_id": "mcp_test",
                    "display_name": "MCP Test",
                    "phone_number": "+15550003333",
                    "templates": [
                        {
                            "name": "hello",
                            "body": "Hello {{1}}",
                            "category": "UTILITY",
                            "language": "en",
                        }
                    ],
                    "ticket": {
                        "title": "MCP onboarding",
                        "goal": "Prove the MCP tool can onboard a client end to end.",
                        "acceptance_criteria": ["Channel ACTIVE", "Template created"],
                        "constraints": ["dry_run"],
                    },
                },
            },
        }
    )
    assert "result" in resp
    content = resp["result"]["content"][0]["text"]
    assert "channel_id" in content or "success" in content
