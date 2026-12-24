# AgentOps Toolkit

A focused Python solution that demonstrates building product with agents:

| Responsibility | Where it lives |
|---|---|
| Build product with agents (Python backend) | `agents/whatsapp_setup.py`, `workflow.py`, skills |
| Improve how the team builds – skills, hooks, review agents, workflows | `skills/`, `hooks/`, `agents/review_agent.py`, `workflow.py` |
| Find where agents fail (missing context, weak checks, unclear specs) | `hooks/`, review agent |
| AI product – WhatsApp channels/templates + MCP | `agents/whatsapp_setup.py`, `mcp/` |
| HTTP API for web / other services | `api/main.py` (FastAPI) |
| Own work end to end | Examples, tests, structured logs + metrics |

## Quick start (local)

```bash
cd agentops-toolkit
pip install -e ".[dev]"
pytest -q

# Demos
PYTHONPATH=src python examples/run_workflow.py
PYTHONPATH=src python examples/demo_review.py
PYTHONPATH=src python examples/mcp_stdio.py

# HTTP API + interactive docs
PYTHONPATH=src uvicorn api.main:app --reload --port 8000
# → http://127.0.0.1:8000/docs
```

## Deploy

### 1. Static site → Netlify

The landing page lives in `web/`. Config is in `netlify.toml`.

1. Push this repo to GitHub.
2. Netlify → **Add new site** → Import from Git.
3. Build settings are already in `netlify.toml`:
   - **Publish directory:** `web`
   - No build command required.
4. Deploy. You get the public docs/landing page.

Optional: after the API is live, set `window.AGENTOPS_API` in `web/index.html` (or inject via env) if you add live demos later.

### 2. API → Render / Railway / Fly / Docker

Same skills, pre-flight, review, and WhatsApp agent — exposed as REST.

**Render (easiest free tier)**  
- New Web Service from the same repo  
- Or use the included `render.yaml` (Blueprint)  
- Start command:  
  `PYTHONPATH=src uvicorn api.main:app --host 0.0.0.0 --port $PORT`

**Railway**  
- New project from repo  
- Uses `Procfile`:  
  `web: PYTHONPATH=src uvicorn api.main:app --host 0.0.0.0 --port $PORT`

**Docker**

```bash
docker build -t agentops-api .
docker run -p 8000:8000 agentops-api
```

**API routes**

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/health` | Liveness |
| GET | `/skills` | List shared skills |
| POST | `/skills/run` | Run a skill |
| POST | `/review` | Review an agent plan |
| POST | `/whatsapp/setup` | Provision channel + templates |
| POST | `/workflow/run` | Run ordered workflow |
| GET | `/metrics` | Metrics summary |

Example:

```bash
curl -X POST "$API_URL/whatsapp/setup" \
  -H "Content-Type: application/json" \
  -d '{
    "client_id": "acme_42",
    "display_name": "Acme Orders",
    "phone_number": "+15551234567",
    "templates": [{
      "name": "order_update",
      "category": "UTILITY",
      "language": "en",
      "body": "Your order {{1}} has shipped."
    }],
    "ticket": {
      "title": "Onboard Acme WhatsApp",
      "goal": "Provision channel and one utility template.",
      "acceptance_criteria": ["Channel ACTIVE", "Template created"],
      "constraints": ["dry_run"]
    }
  }'
```

## Design decisions

1. **Skills** are the shared unit — schema + required context declared so agents and humans share contracts.
2. **Pre-flight gate** blocks low context scores and vague tickets before side effects.
3. **Review agent** catches unknown skills, missing context, and safety issues (e.g. provision without `business_verified`).
4. **WhatsApp agent** is a product path: context → review → pre-flight → channel → templates → metrics.
5. **MCP + HTTP** both call the same skills/agents — single source of truth.
6. **Observability** is first-class (structured logs + metrics sink).

## Layout

```
api/               FastAPI HTTP surface
web/               Netlify static site
src/agentops/
  skills/          Shared capabilities
  hooks/           Context, spec, pre-flight
  agents/          Review + WhatsApp setup
  mcp/             MCP tools + server
  workflow.py
  observability.py
examples/
tests/
netlify.toml
Dockerfile
Procfile
render.yaml
```

## Extending

- **New skill:** subclass `Skill`, set `input_schema` + `requires_context`, register on import.
- **Real WhatsApp API:** replace dry-run bodies in skills with `httpx` calls; agents and API stay the same.
- **Real MCP transport:** wrap `MCPServer.handle` with the official `mcp` Python SDK.
