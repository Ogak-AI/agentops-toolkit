from __future__ import annotations
import time
import uuid
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

class Ticket(BaseModel):
    id: str
    title: str
    goal: str
    acceptance_criteria: List[str]
    requester: str = ""
    client_id: Optional[str] = None
    constraints: List[str] = Field(default_factory=list)
    status: str = "open"  # open | in_progress | done | blocked
    created_at: float
    updated_at: float

class RunRecord(BaseModel):
    id: str
    kind: str  # whatsapp_setup | workflow | review | skill
    ticket_id: Optional[str] = None
    success: bool
    summary: str
    detail: Dict[str, Any] = Field(default_factory=dict)
    failure_categories: List[str] = Field(default_factory=list)
    created_at: float

class AppStore:
    """In-memory product state — swap for DB in production."""

    def __init__(self) -> None:
        self.tickets: Dict[str, Ticket] = {}
        self.runs: List[RunRecord] = []

    def create_ticket(self, data: Dict[str, Any]) -> Ticket:
        now = time.time()
        t = Ticket(
            id=str(uuid.uuid4())[:8],
            title=data["title"],
            goal=data["goal"],
            acceptance_criteria=data.get("acceptance_criteria") or [],
            requester=data.get("requester") or "",
            client_id=data.get("client_id"),
            constraints=data.get("constraints") or [],
            status="open",
            created_at=now,
            updated_at=now,
        )
        self.tickets[t.id] = t
        return t

    def list_tickets(self) -> List[Ticket]:
        return sorted(self.tickets.values(), key=lambda t: t.created_at, reverse=True)

    def get_ticket(self, ticket_id: str) -> Optional[Ticket]:
        return self.tickets.get(ticket_id)

    def update_ticket_status(self, ticket_id: str, status: str) -> Optional[Ticket]:
        t = self.tickets.get(ticket_id)
        if not t:
            return None
        t.status = status
        t.updated_at = time.time()
        return t

    def add_run(self, kind: str, success: bool, summary: str,
                detail: Optional[Dict[str, Any]] = None,
                ticket_id: Optional[str] = None,
                failure_categories: Optional[List[str]] = None) -> RunRecord:
        r = RunRecord(
            id=str(uuid.uuid4())[:8],
            kind=kind,
            ticket_id=ticket_id,
            success=success,
            summary=summary,
            detail=detail or {},
            failure_categories=failure_categories or [],
            created_at=time.time(),
        )
        self.runs.insert(0, r)
        self.runs = self.runs[:100]
        return r

    def list_runs(self, limit: int = 50) -> List[RunRecord]:
        return self.runs[:limit]

    def failure_stats(self) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        for r in self.runs:
            if not r.success:
                for cat in (r.failure_categories or ["unknown"]):
                    counts[cat] = counts.get(cat, 0) + 1
        return counts

store = AppStore()
