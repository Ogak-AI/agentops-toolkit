import { useEffect, useState } from "react";
import { api } from "../lib/api";

export function Mcp() {
  const [tools, setTools] = useState<{ name: string; description: string }[]>([]);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    api.mcpTools()
      .then((r) => setTools(r.tools))
      .catch((e) => setErr(String(e.message || e)));
  }, []);

  return (
    <div className="page">
      <div className="page-head">
        <div>
          <h1>MCP server</h1>
          <p className="sub">Same product capabilities exposed as tools for IDEs and other agents.</p>
        </div>
      </div>
      {err && <p className="error">{err}</p>}
      <div className="skill-grid">
        {tools.map((t) => (
          <article key={t.name} className="skill-card">
            <h3><code>{t.name}</code></h3>
            <p>{t.description}</p>
          </article>
        ))}
      </div>
    </div>
  );
}
