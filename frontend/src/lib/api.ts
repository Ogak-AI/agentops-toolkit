const BASE =
  (import.meta as any).env?.VITE_API_URL?.replace(/\/$/, "") || "/api";

async function req<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(init?.headers || {}) },
    ...init,
  });
  if (!res.ok) {
    const t = await res.text();
    throw new Error(t || res.statusText);
  }
  return res.json();
}

export type Ticket = {
  id: string;
  title: string;
  goal: string;
  acceptance_criteria: string[];
  requester: string;
  client_id?: string | null;
  constraints: string[];
  status: string;
  created_at: number;
  updated_at: number;
};

export type Skill = {
  name: string;
  description: string;
  requires_context: string[];
  input_schema: Record<string, string>;
};

export type Run = {
  id: string;
  kind: string;
  ticket_id?: string | null;
  success: boolean;
  summary: string;
  detail: Record<string, unknown>;
  failure_categories: string[];
  created_at: number;
};

export const api = {
  health: () => req<{ status: string }>("/health"),
  metrics: () => req<Record<string, unknown>>("/metrics"),
  tickets: {
    list: () => req<{ tickets: Ticket[] }>("/tickets"),
    create: (body: {
      title: string;
      goal: string;
      acceptance_criteria: string[];
      requester?: string;
      client_id?: string;
      constraints?: string[];
    }) =>
      req<{ ticket: Ticket; ready: boolean; spec_issues: { field: string; message: string; severity: string }[] }>(
        "/tickets",
        { method: "POST", body: JSON.stringify(body) }
      ),
    setStatus: (id: string, status: string) =>
      req<Ticket>(`/tickets/${id}/status?status=${encodeURIComponent(status)}`, {
        method: "PATCH",
      }),
  },
  skills: {
    list: () => req<{ skills: Skill[] }>("/skills"),
  },
  review: (plan: object, context: object) =>
    req<{
      approved: boolean;
      summary: string;
      findings: { category: string; severity: string; message: string; suggestion: string }[];
    }>("/review", { method: "POST", body: JSON.stringify({ plan, context }) }),
  whatsapp: (body: object) =>
    req<{
      success: boolean;
      channel_id?: string | null;
      template_ids: string[];
      errors: string[];
      preflight_messages: string[];
    }>("/whatsapp/setup", { method: "POST", body: JSON.stringify(body) }),
  workflow: (body: object) =>
    req<Record<string, unknown>>("/workflow/run", {
      method: "POST",
      body: JSON.stringify(body),
    }),
  runs: () => req<{ runs: Run[] }>("/runs"),
  failures: () =>
    req<{ by_category: Record<string, number>; recent_failures: Run[] }>("/failures"),
  mcpTools: () => req<{ tools: { name: string; description: string }[] }>("/mcp/tools"),
};
