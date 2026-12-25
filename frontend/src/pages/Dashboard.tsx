import { useEffect, useState } from "react";
import { api, Run } from "../lib/api";

export function Dashboard() {
  const [metrics, setMetrics] = useState<Record<string, unknown> | null>(null);
  const [runs, setRuns] = useState<Run[]>([]);
  const [failures, setFailures] = useState<Record<string, number>>({});
  const [err, setErr] = useState<string | null>(null);

  const load = () => {
    Promise.all([api.metrics(), api.runs(), api.failures()])
      .then(([m, r, f]) => {
        setMetrics(m);
        setRuns(r.runs);
        setFailures(f.by_category);
      })
      .catch((e) => setErr(String(e.message || e)));
  };

  useEffect(() => { load(); }, []);

  if (err) {
    return (
      <div className="page">
        <h1>Production watch</h1>
        <p className="error">API unreachable: {err}. Start the backend on :8000.</p>
      </div>
    );
  }

  const byName = (metrics?.by_name as Record<string, number>) || {};

  return (
    <div className="page">
      <div className="page-head">
        <div>
          <h1>Production watch</h1>
          <p className="sub">Own the work after ship — runs, failures, metrics.</p>
        </div>
        <button type="button" className="btn" onClick={load}>Refresh</button>
      </div>

      <div className="stat-row">
        <div className="stat">
          <span className="stat-label">Runs</span>
          <span className="stat-value">{String(metrics?.runs_total ?? "—")}</span>
        </div>
        <div className="stat">
          <span className="stat-label">Open tickets</span>
          <span className="stat-value">{String(metrics?.tickets_open ?? "—")}</span>
        </div>
        <div className="stat">
          <span className="stat-label">Metric events</span>
          <span className="stat-value">{String(metrics?.total_events ?? "—")}</span>
        </div>
      </div>

      <div className="two-col">
        <section className="panel">
          <h2>Failure causes</h2>
          <p className="sub">Where agents fail — fix the cause, not just the symptom.</p>
          {Object.keys(failures).length === 0 ? (
            <p className="muted">No failures recorded yet.</p>
          ) : (
            <ul className="fail-list">
              {Object.entries(failures).map(([k, v]) => (
                <li key={k}><code>{k}</code> <strong>{v}</strong></li>
              ))}
            </ul>
          )}
          {Object.keys(byName).length > 0 && (
            <>
              <h3 className="mt">Event counts</h3>
              <ul className="fail-list">
                {Object.entries(byName).map(([k, v]) => (
                  <li key={k}><code>{k}</code> <strong>{v}</strong></li>
                ))}
              </ul>
            </>
          )}
        </section>

        <section className="panel">
          <h2>Recent runs</h2>
          {runs.length === 0 ? (
            <p className="muted">No runs yet. Create a ticket and run an agent.</p>
          ) : (
            <ul className="run-list">
              {runs.slice(0, 12).map((r) => (
                <li key={r.id} className={r.success ? "ok" : "bad"}>
                  <span className="badge">{r.kind}</span>
                  <span className="run-sum">{r.summary}</span>
                  <span className="run-time">{new Date(r.created_at * 1000).toLocaleTimeString()}</span>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </div>
  );
}
