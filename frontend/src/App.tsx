import { useState } from "react";
import { Dashboard } from "./pages/Dashboard";
import { Tickets } from "./pages/Tickets";
import { Skills } from "./pages/Skills";
import { WhatsApp } from "./pages/WhatsApp";
import { ReviewLab } from "./pages/ReviewLab";
import { Mcp } from "./pages/Mcp";

type Page = "dashboard" | "tickets" | "skills" | "whatsapp" | "review" | "mcp";

const NAV: { id: Page; label: string; hint: string }[] = [
  { id: "dashboard", label: "Production", hint: "Watch runs & failures" },
  { id: "tickets", label: "Tickets", hint: "From the real need" },
  { id: "skills", label: "Skills", hint: "Team-shared capabilities" },
  { id: "whatsapp", label: "WhatsApp agent", hint: "AI product setup" },
  { id: "review", label: "Review lab", hint: "Why agents fail" },
  { id: "mcp", label: "MCP", hint: "Tool surface" },
];

export default function App() {
  const [page, setPage] = useState<Page>("dashboard");

  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="brand">
          <span className="logo">AgentOps</span>
          <span className="brand-sub">ticket → production</span>
        </div>
        <nav>
          {NAV.map((item) => (
            <button
              key={item.id}
              type="button"
              className={page === item.id ? "nav-item active" : "nav-item"}
              onClick={() => setPage(item.id)}
            >
              <span className="nav-label">{item.label}</span>
              <span className="nav-hint">{item.hint}</span>
            </button>
          ))}
        </nav>
      </aside>
      <main className="content">
        {page === "dashboard" && <Dashboard />}
        {page === "tickets" && <Tickets />}
        {page === "skills" && <Skills />}
        {page === "whatsapp" && <WhatsApp />}
        {page === "review" && <ReviewLab />}
        {page === "mcp" && <Mcp />}
      </main>
    </div>
  );
}
