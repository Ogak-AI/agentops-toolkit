import { useEffect, useState } from "react";
import { api, Skill } from "../lib/api";

export function Skills() {
  const [skills, setSkills] = useState<Skill[]>([]);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    api.skills.list()
      .then((r) => setSkills(r.skills))
      .catch((e) => setErr(String(e.message || e)));
  }, []);

  return (
    <div className="page">
      <div className="page-head">
        <div>
          <h1>Shared skills</h1>
          <p className="sub">Capabilities the whole team registers and reuses every day — explicit inputs and required context.</p>
        </div>
      </div>
      {err && <p className="error">{err}</p>}
      <div className="skill-grid">
        {skills.map((s) => (
          <article key={s.name} className="skill-card">
            <h3><code>{s.name}</code></h3>
            <p>{s.description}</p>
            <div className="skill-meta">
              <div>
                <span className="label">Requires context</span>
                {s.requires_context.length === 0 ? (
                  <span className="muted">none</span>
                ) : (
                  s.requires_context.map((k) => <code key={k}>{k}</code>)
                )}
              </div>
              <div>
                <span className="label">Inputs</span>
                {Object.keys(s.input_schema).map((k) => (
                  <code key={k}>{k}</code>
                ))}
              </div>
            </div>
          </article>
        ))}
      </div>
    </div>
  );
}
