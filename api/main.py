from __future__ import annotations
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from agentops.agents.review_agent import ReviewAgent
from agentops.agents.whatsapp_setup import (
    TemplateRequest, WhatsAppSetupAgent, WhatsAppSetupRequest,
)
from agentops.hooks.spec_validator import SpecValidator
from agentops.mcp.tools import TOOL_SPECS
from agentops.observability import metrics
from agentops.skills.registry import registry
from agentops.store import store
from agentops.workflow import AgentWorkflow

app = FastAPI(title="AgentOps", version="0.2.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
)

# ---------- models ----------

class TicketCreate(BaseModel):
    title: str
    goal: str
    acceptance_criteria: List[str] = Field(min_length=1)
    requester: str = ""
    client_id: Optional[str] = None
    constraints: List[str] = Field(default_factory=list)

class TemplateIn(BaseModel):
    name: str
    category: str = "UTILITY"
    language: str = "en"
    body: str

class SetupWhatsAppBody(BaseModel):
    client_id: str
    display_name: str
    phone_number: str
    templates: List[TemplateIn] = Field(default_factory=list)
    ticket_id: Optional[str] = None
    ticket: Optional[Dict[str, Any]] = None

class ReviewBody(BaseModel):
    plan: Dict[str, Any]
    context: Dict[str, Any] = Field(default_factory=dict)

class WorkflowStep(BaseModel):
    skill: str
    inputs: Dict[str, Any] = Field(default_factory=dict)
    update_context_from: List[str] = Field(default_factory=list)

class WorkflowBody(BaseModel):
    name: str = "workflow"
    steps: List[WorkflowStep]
    context: Dict[str, Any] = Field(default_factory=dict)
    ticket_id: Optional[str] = None
    ticket: Optional[Dict[str, Any]] = None

class SkillRunBody(BaseModel):
    name: str
    arguments: Dict[str, Any] = Field(default_factory=dict)

# ---------- health / metrics ----------

@app.get("/health")
def health():
    return {"status": "ok", "service": "agentops", "version": "0.2.0"}

@app.get("/metrics")
def get_metrics():
    return {
        **metrics.summary(),
        "failure_categories": store.failure_stats(),
        "tickets_open": sum(1 for t in store.list_tickets() if t.status == "open"),
        "runs_total": len(store.list_runs()),
    }

# ---------- tickets (talk to the person who needs it) ----------

@app.get("/tickets")
def list_tickets():
    return {"tickets": [t.model_dump() for t in store.list_tickets()]}

@app.post("/tickets")
def create_ticket(body: TicketCreate):
    raw = body.model_dump()
    issues = SpecValidator().validate(raw)
    ticket = store.create_ticket(raw)
    return {
        "ticket": ticket.model_dump(),
        "spec_issues": [{"field": i.field, "message": i.message, "severity": i.severity} for i in issues],
        "ready": all(i.severity != "error" for i in issues),
    }

@app.get("/tickets/{ticket_id}")
def get_ticket(ticket_id: str):
    t = store.get_ticket(ticket_id)
    if not t:
        raise HTTPException(404, "Ticket not found")
    return t.model_dump()

@app.patch("/tickets/{ticket_id}/status")
def patch_ticket_status(ticket_id: str, status: str):
    t = store.update_ticket_status(ticket_id, status)
    if not t:
        raise HTTPException(404, "Ticket not found")
    return t.model_dump()

# ---------- skills (team shares) ----------

@app.get("/skills")
def list_skills():
    return {"skills": registry.describe()}

@app.post("/skills/run")
def run_skill(body: SkillRunBody):
    try:
        skill = registry.get(body.name)
    except KeyError as e:
        raise HTTPException(404, str(e)) from e
    result = skill.run(**body.arguments)
    store.add_run("skill", result.success, f"skill:{body.name}", result.model_dump())
    return result.model_dump()

# ---------- review (find where agents fail) ----------

@app.post("/review")
def review_plan(body: ReviewBody):
    report = ReviewAgent().review_plan(body.plan, body.context)
    cats = list({f.category for f in report.findings if f.severity == "error"})
    store.add_run(
        "review", report.approved, report.summary,
        report.model_dump(), failure_categories=cats if not report.approved else [],
    )
    return report.model_dump()

# ---------- WhatsApp agent (AI product) ----------

@app.post("/whatsapp/setup")
def setup_whatsapp(body: SetupWhatsAppBody):
    ticket = body.ticket
    if body.ticket_id and not ticket:
        t = store.get_ticket(body.ticket_id)
        if t:
            ticket = t.model_dump()
            store.update_ticket_status(body.ticket_id, "in_progress")
    req = WhatsAppSetupRequest(
        client_id=body.client_id,
        display_name=body.display_name,
        phone_number=body.phone_number,
        templates=[TemplateRequest(**t.model_dump()) for t in body.templates],
        ticket=ticket,
    )
    result = WhatsAppSetupAgent().run(req)
    cats = []
    if not result.success:
        for e in result.errors:
            if "context" in e.lower():
                cats.append("missing_context")
            elif "spec" in e.lower() or "ticket" in e.lower():
                cats.append("unclear_spec")
            else:
                cats.append("other")
    store.add_run(
        "whatsapp_setup", result.success,
        f"channel={result.channel_id}" if result.success else "; ".join(result.errors)[:120],
        result.model_dump(), ticket_id=body.ticket_id, failure_categories=cats,
    )
    if body.ticket_id:
        store.update_ticket_status(body.ticket_id, "done" if result.success else "blocked")
    return result.model_dump()

# ---------- workflows ----------

@app.post("/workflow/run")
def run_workflow(body: WorkflowBody):
    ticket = body.ticket
    if body.ticket_id and not ticket:
        t = store.get_ticket(body.ticket_id)
        if t:
            ticket = t.model_dump()
    wf = AgentWorkflow(body.name).with_context(**body.context)
    for step in body.steps:
        wf.add_step(step.skill, inputs=step.inputs, update_context_from=step.update_context_from)
    result = wf.run(ticket=ticket)
    store.add_run("workflow", result["success"], body.name, result,
                  ticket_id=body.ticket_id,
                  failure_categories=[] if result["success"] else ["workflow_blocked"])
    return result

# ---------- runs / production watch ----------

@app.get("/runs")
def list_runs(limit: int = 50):
    return {"runs": [r.model_dump() for r in store.list_runs(limit)]}

@app.get("/failures")
def failure_breakdown():
    return {
        "by_category": store.failure_stats(),
        "recent_failures": [
            r.model_dump() for r in store.list_runs(30) if not r.success
        ],
    }

# ---------- MCP surface listing ----------

@app.get("/mcp/tools")
def mcp_tools():
    return {"tools": TOOL_SPECS}
