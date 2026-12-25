import { FormEvent, useEffect, useState } from "react";
import { api, Ticket } from "../lib/api";

export function WhatsApp() {
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [ticketId, setTicketId] = useState("");
  const [clientId, setClientId] = useState("acme_42");
  const [displayName, setDisplayName] = useState("Acme Orders");
  const [phone, setPhone] = useState("+15551234567");
  const [tplName, setTplName] = useState("order_update");
  const [tplBody, setTplBody] = useState("Your order {{1}} has shipped. Track: {{2}}");
  const [result, setResult] = useState<unknown>(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    api.tickets.list().then((r) => setTickets(r.tickets.filter((t) => t.status === "open" || t.status === "blocked"))).catch(() => {});
  }, []);

  useEffect(() => {
    const t = tickets.find((x) => x.id === ticketId);
    if (t?.client_id) setClientId(t.client_id);
  }, [ticketId, tickets]);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setBusy(true);
    setErr(null);
    setResult(null);
    try {
      const body: Record<string, unknown> = {
        client_id: clientId,
        display_name: displayName,
        phone_number: phone,
        templates: [{ name: tplName, category: "UTILITY", language: "en", body: tplBody }],
      };
      if (ticketId) body.ticket_id = ticketId;
      else {
        body.ticket = {
          title: `Onboard ${displayName}`,
          goal: `Provision WhatsApp channel and template for ${clientId}.`,
          acceptance_criteria: ["Channel ACTIVE", "Template created"],
          constraints: ["dry_run"],
        };
      }
      const res = await api.whatsapp(body);
      setResult(res);
    } catch (ex) {
      setErr(String((ex as Error).message || ex));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="page">
      <div className="page-head">
        <div>
          <h1>WhatsApp setup agent</h1>
          <p className="sub">AI product path: context → review → pre-flight → channel → templates.</p>
        </div>
      </div>

      <div className="two-col">
        <section className="panel">
          <form className="form" onSubmit={onSubmit}>
            <label>
              Link ticket (optional)
              <select value={ticketId} onChange={(e) => setTicketId(e.target.value)}>
                <option value="">— none / ad-hoc ticket —</option>
                {tickets.map((t) => (
                  <option key={t.id} value={t.id}>{t.title} ({t.id})</option>
                ))}
              </select>
            </label>
            <label>Client ID<input value={clientId} onChange={(e) => setClientId(e.target.value)} required /></label>
            <label>Display name<input value={displayName} onChange={(e) => setDisplayName(e.target.value)} required /></label>
            <label>Phone<input value={phone} onChange={(e) => setPhone(e.target.value)} required /></label>
            <label>Template name<input value={tplName} onChange={(e) => setTplName(e.target.value)} required /></label>
            <label>Template body<textarea value={tplBody} onChange={(e) => setTplBody(e.target.value)} rows={3} required /></label>
            <button type="submit" className="btn" disabled={busy}>{busy ? "Running…" : "Run agent"}</button>
          </form>
        </section>
        <section className="panel">
          <h2>Result</h2>
          {err && <p className="error">{err}</p>}
          {result ? (
            <pre className="code-out">{JSON.stringify(result, null, 2)}</pre>
          ) : (
            <p className="muted">Run the agent to see channel and template IDs, or blocking errors from review / pre-flight.</p>
          )}
        </section>
      </div>
    </div>
  );
}
