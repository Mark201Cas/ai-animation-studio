// Typed client for the Python engine. Shapes mirror engine/studio_engine/models.py.

export type Language = "en" | "fil";

export interface ToolStatus {
  name: string;
  purpose: string;
  required: boolean;
  found: boolean;
  version: string | null;
  path: string | null;
  install_hint: string;
}

export interface Health {
  ok: boolean;
  platform: string;
  missing: string[];
  tools: ToolStatus[];
  projects_dir: string;
}

export interface Project {
  schema_version: number;
  id: string;
  title: string;
  logline: string;
  languages: Language[];
  created_at: string;
  updated_at: string;
  characters: unknown[];
  scenes: unknown[];
}

export interface FolderStatus {
  folder: string;
  purpose: string;
  exists: boolean;
  files: number;
  path: string;
}

export class ApiError extends Error {}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(path, {
      ...init,
      headers: { "Content-Type": "application/json", ...init?.headers },
    });
  } catch {
    throw new ApiError("Can't reach the engine. Is it running on port 8000?");
  }
  if (!res.ok) {
    let detail = `${res.status} ${res.statusText}`;
    try {
      const body = await res.json();
      if (typeof body.detail === "string") detail = body.detail;
      else if (Array.isArray(body.detail)) detail = body.detail.map((d: { msg: string }) => d.msg).join("; ");
    } catch {
      // keep the status text
    }
    // Vite's proxy answers 502/504 when the engine is down.
    if (res.status === 502 || res.status === 504) detail = "Can't reach the engine. Is it running on port 8000?";
    throw new ApiError(detail);
  }
  return res.json() as Promise<T>;
}

export const api = {
  health: () => request<Health>("/api/health"),
  listProjects: () => request<Project[]>("/api/projects"),
  getProject: (id: string) => request<Project>(`/api/projects/${encodeURIComponent(id)}`),
  createProject: (body: { title: string; logline: string; languages: Language[] }) =>
    request<Project>("/api/projects", { method: "POST", body: JSON.stringify(body) }),
  updateProject: (id: string, body: Partial<Pick<Project, "title" | "logline" | "languages">>) =>
    request<Project>(`/api/projects/${encodeURIComponent(id)}`, { method: "PATCH", body: JSON.stringify(body) }),
  folders: (id: string) => request<FolderStatus[]>(`/api/projects/${encodeURIComponent(id)}/folders`),
};
