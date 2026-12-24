"""HTTP API surface for AgentOps Toolkit.

Deploy this on Render / Railway / Fly / any Python host.
The same skills, pre-flight gates, review agent, and WhatsApp setup
logic are reused — no duplication.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

# Allow running from repo root without install
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from agentops.agents.review_agent import ReviewAgent
from agentops.agents.whatsapp_setup import (
    TemplateRequest,
    WhatsAppSetupAgent,
    WhatsAppSetupRequest,
)
from agentops.observability import metrics
from agentops.skills.registry import registry
from agentops.workflow import AgentWorkflow

app = FastAPI(
    title="AgentOps Toolkit API",
    description=(
        "Product agents for WhatsApp channel/template setup, "
        "shared skills, review gates, and pre-flight checks."
    ),
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- request / response models ----------

class SkillRunRequest(BaseModel):
    name: str
    arguments: Dict[str, Any] = Field(default_factory=dict)


class ReviewPlanRequest(BaseModel):
    plan: Dict[str, Any]
    context: Dict[str, Any] = Field(default_factory=dict)


class TemplateIn(BaseModel):
    name: str
    category: str = "UTILITY"
    language: str = "en"
    body: str


class SetupWhatsAppRequest(BaseModel):
    client_id: str
    display_name: str
    phone_number: str
    templates: List[TemplateIn] = Field(default_factory=list)
    ticket: Optional[Dict[str, Any]] = None


class WorkflowStep(BaseModel):
    skill: str
    inputs: Dict[str, Any] = Field(default_factory=dict)
    update_context_from: List[str] = Field(default_factory=list)


class WorkflowRequest(BaseModel):
    name: str = "api_workflow"
    steps: List[WorkflowStep]
    context: Dict[str, Any] = Field(default_factory=dict)
    ticket: Optional[Dict[str, Any]] = None


# ---------- routes ----------

@app.get("/health")
def health():
    return {"status": "ok", "service": "agentops-toolkit"}


@app.get("/skills")
def list_skills():
    return {"skills": registry.describe()}


@app.post("/skills/run")
def run_skill(body: SkillRunRequest):
    try:
        skill = registry.get(body.name)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    result = skill.run(**body.arguments)
    return result.model_dump()


@app.post("/review")
def review_plan(body: ReviewPlanRequest):
    agent = ReviewAgent()
    report = agent.review_plan(body.plan, body.context)
    return report.model_dump()


@app.post("/whatsapp/setup")
def setup_whatsapp(body: SetupWhatsAppRequest):
    agent = WhatsAppSetupAgent()
    req = WhatsAppSetupRequest(
        client_id=body.client_id,
        display_name=body.display_name,
        phone_number=body.phone_number,
        templates=[TemplateRequest(**t.model_dump()) for t in body.templates],
        ticket=body.ticket,
    )
    result = agent.run(req)
    return result.model_dump()


@app.post("/workflow/run")
def run_workflow(body: WorkflowRequest):
    wf = AgentWorkflow(body.name).with_context(**body.context)
    for step in body.steps:
        wf.add_step(
            step.skill,
            inputs=step.inputs,
            update_context_from=step.update_context_from,
        )
    return wf.run(ticket=body.ticket)


@app.get("/metrics")
def get_metrics():
    return metrics.summary()


# Local dev entrypoint: uvicorn api.main:app --reload --port 8000
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, reload=True)
