"""Smoke tests for the FastAPI surface (no server required)."""

from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_list_skills():
    r = client.get("/skills")
    assert r.status_code == 200
    names = [s["name"] for s in r.json()["skills"]]
    assert "fetch_client_context" in names


def test_whatsapp_setup():
    r = client.post(
        "/whatsapp/setup",
        json={
            "client_id": "api_test",
            "display_name": "API Test",
            "phone_number": "+15550004444",
            "templates": [
                {
                    "name": "hello",
                    "body": "Hello {{1}}",
                    "category": "UTILITY",
                    "language": "en",
                }
            ],
            "ticket": {
                "title": "API onboarding test",
                "goal": "Verify the HTTP setup endpoint works end to end.",
                "acceptance_criteria": ["Channel ACTIVE", "Template created"],
                "constraints": ["dry_run"],
            },
        },
    )
    assert r.status_code == 200
    body = r.json()
    assert body["success"] is True
    assert body["channel_id"]
    assert len(body["template_ids"]) == 1
