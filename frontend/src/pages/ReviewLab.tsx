import { useState } from "react";
import { api } from "../lib/api";

export function ReviewLab() {
  const [report, setReport] = useState<{
    approved: boolean;
    summary: string;
    findings: { category: string; severity: string; message: string; suggestion: string }[];
  } | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function run(kind: "bad" | "good") {
    setBusy(true);
    setErr(null);
    setReport(null);
    try {
      const plan =
        kind === "bad"
          ? { steps: [{ skill: "provision_whatsapp_channel" }, { skill: "nonexistent_skill" }] }
          : { steps: [{ skill: "provision_whatsapp_channel" }, { skill: "create_whatsapp_template" }] };
      const context =
        kind === "bad"
          ? { client_id: "acme_42" }
          : { client_id: "acme_42", waba_id: "waba_acme", business_verified: true };
      setReport(await api.review(plan, context));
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
          <h1>Review lab</h1>
          <p className="sub">Find where agents fail: missing context, weak checks, unclear specs — before side effects.</p>
        </div>
      </div>

      <div className="btn-row">
        <button type="button" className="btn danger" disabled={busy} onClick={() => run("bad")}>
          Review broken plan
        </button>
        <button type="button" className="btn" disabled={busy} onClick={() => run("good")}>
          Review solid plan
        </button>
      </div>

      {err && <p className="error">{err}</p>}

      {report && (
        <section className={`panel ${report.approved ? "panel-ok" : "panel-bad"}`}>
          <h2>{report.approved ? "Approved" : "Blocked"} — {report.summary}</h2>
          <ul className="findings">
            {report.findings.map((f, i) => (
              <li key={i}>
                <span className="badge">{f.category}</span>
                <span className={`sev sev-${f.severity}`}>{f.severity}</span>
                <div>
                  <p>{f.message}</p>
                  {f.suggestion && <p className="muted">→ {f.suggestion}</p>}
                </div>
              </li>
            ))}
          </ul>
        </section>
      )}

      <section className="panel mt">
        <h2>Failure modes we gate on</h2>
        <ul className="plain-list">
          <li><strong>missing_context</strong> — skill requires keys not present in runtime context</li>
          <li><strong>weak_check</strong> — unknown skill, missing verification flags</li>
          <li><strong>unclear_spec</strong> — empty plan steps, vague tickets without acceptance criteria</li>
          <li><strong>safety</strong> — side effects without business_verified (and similar)</li>
        </ul>
      </section>
    </div>
  );
}
