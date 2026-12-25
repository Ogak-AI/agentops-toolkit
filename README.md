# AgentOps

**Real application** for building product with agents — not a docs site.

## What you do in the app

| Nav | Responsibility |
|-----|----------------|
| **Tickets** | Talk to the person who needs it; capture goal + acceptance criteria |
| **Skills** | Shared capabilities the team reuses every day |
| **WhatsApp agent** | AI product: provision channels & templates (review + pre-flight) |
| **Review lab** | Find failures: missing context, weak checks, unclear specs |
| **MCP** | Tool surface for IDEs / other agents |
| **Production** | Watch runs, failure causes, metrics after ship |

Python backend (skills, hooks, agents, MCP, tickets/runs store) + TypeScript React app.

## Local

```bash
# API
pip install -e .
PYTHONPATH=src uvicorn api.main:app --reload --port 8000

# App
cd frontend && npm install && npm run dev
# http://127.0.0.1:5173
```

Set `VITE_API_URL` for a remote API. Dev proxy maps `/api` → `:8000`.

## Deploy

- **Frontend → Netlify** (`netlify.toml` builds `frontend/`)
- **API → Render / Railway / Fly** (`Dockerfile`, `Procfile`)

```bash
pytest -q
```
