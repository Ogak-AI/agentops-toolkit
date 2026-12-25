import { FormEvent, useEffect, useState } from "react";
import { api, Ticket } from "../lib/api";

export function Tickets() {
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [title, setTitle] = useState("");
  const [goal, setGoal] = useState("");
  const [criteria, setCriteria] = useState("");
  const [requester, setRequester] = useState("");
  const [clientId, setClientId] = useState("");
  const [constraints, setConstraints] = useState("dry_run");
  const [issues, setIssues] = useState<{ field: string; message: string; severity: string }[]>([]);
  const [msg, setMsg] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);

  const load = () => api.tickets.list().then((r) => setTickets(r.tickets)).catch((e) => setErr(String(e.message || e)));
  useEffect(() => { load(); }, []);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMsg(null);
    setIssues([]);
    try {
      const res = await api.tickets.create({
        title,
        goal,
        acceptance_criteria: criteria.split("\n").map((s) => s.trim()).filter(Boolean),
        requester,
        client_id: clientId || undefined,
        constraints: constraints.split(",").map((s) => s.trim()).filter(Boolean),
      });
      setIssues(res.spec_issues);
      setMsg(res.ready ? `Ticket ${res.ticket.id} created — ready for agents.` : `Ticket ${res.ticket.id} created with spec issues.`);
      setTitle(""); setGoal(""); setCriteria("");
      load();
    } catch (ex) {
      setErr(String((ex as Error).message || ex));
    }
  }

  return (
    <div className="page">
      <div className="page-head">
        <div>
          <h1>Tickets</h1>
          <p className="sub">Talk to the person who needs it — capture goal and acceptance criteria before agents run.</p>
        </div>
      </div>

      {err && <p className="error">{err}</p>}

      <div className="two-col">
        <section className="panel">
          <h2>New ticket</h2>
          <form className="form" onSubmit={onSubmit}>
            <label>Title<input value={title} onChange={(e) => setTitle(e.target.value)} required placeholder="Onboard Acme WhatsApp" /></label>
            <label>Requester<input value={requester} onChange={(e) => setRequester(e.target.value)} placeholder="Who asked for this?" /></label>
            <label>Client ID<input value={clientId} onChange={(e) => setClientId(e.target.value)} placeholder="acme_42" /></label>
            <label>Goal<textarea value={goal} onChange={(e) => setGoal(e.target.value)} rows={3} required placeholder="Clear outcome in one or two sentences…" /></label>
            <label>Acceptance criteria (one per line)
              <textarea value={criteria} onChange={(e) => setCriteria(e.target.value)} rows={3} required placeholder={"Channel is ACTIVE\nTemplate PENDING_REVIEW"} />
            </label>
            <label>Constraints (comma-separated)
              <input value={constraints} onChange={(e) => setConstraints(e.target.value)} />
            </label>
            <button type="submit" className="btn">Create ticket</button>
          </form>
          {msg && <p className="ok-msg">{msg}</p>}
          {issues.length > 0 && (
            <ul className="issue-list">
              {issues.map((i, idx) => (
                <li key={idx} className={i.severity === "error" ? "bad" : "warn"}>
                  <code>{i.field}</code> {i.message}
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="panel">
          <h2>Board</h2>
          {tickets.length === 0 ? (
            <p className="muted">No tickets yet.</p>
          ) : (
            <ul className="ticket-list">
              {tickets.map((t) => (
                <li key={t.id}>
                  <div className="ticket-top">
                    <strong>{t.title}</strong>
                    <span className={`status status-${t.status}`}>{t.status}</span>
                  </div>
                  <p className="muted">{t.goal}</p>
                  <div className="ticket-meta">
                    <code>{t.id}</code>
                    {t.requester && <span>{t.requester}</span>}
                    {t.client_id && <span>client: {t.client_id}</span>}
                  </div>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </div>
  );
}
