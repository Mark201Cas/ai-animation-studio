import { useCallback, useEffect, useState, type FormEvent } from "react";
import { api, type FolderStatus, type Health, type Language, type Project } from "./api";

const LANGUAGE_NAMES: Record<Language, string> = { en: "English", fil: "Filipino / Tagalog" };

function useAsync<T>(load: () => Promise<T>, deps: unknown[]) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const run = useCallback(load, deps);
  const reload = useCallback(() => {
    setLoading(true);
    run()
      .then((d) => {
        setData(d);
        setError(null);
      })
      .catch((e: Error) => setError(e.message))
      .finally(() => setLoading(false));
  }, [run]);
  useEffect(reload, [reload]);
  return { data, error, loading, reload, setData };
}

function LanguagePicker({ value, onChange }: { value: Language[]; onChange: (v: Language[]) => void }) {
  return (
    <fieldset className="languages">
      <legend>Narration languages</legend>
      {(Object.keys(LANGUAGE_NAMES) as Language[]).map((lang) => (
        <label key={lang}>
          <input
            type="checkbox"
            checked={value.includes(lang)}
            onChange={(e) =>
              onChange(e.target.checked ? [...value, lang] : value.filter((l) => l !== lang))
            }
          />
          {LANGUAGE_NAMES[lang]}
        </label>
      ))}
    </fieldset>
  );
}

function HealthPanel() {
  const { data, error, loading, reload } = useAsync<Health>(api.health, []);
  return (
    <section className="card">
      <header className="card-head">
        <h2>Setup check</h2>
        <button onClick={reload} disabled={loading}>
          {loading ? "Checking…" : "Check again"}
        </button>
      </header>
      {error && <p className="error">{error}</p>}
      {data && (
        <>
          <p className={data.ok ? "ok" : "error"}>
            {data.ok
              ? "All required tools are installed."
              : `Missing: ${data.missing.join(", ")}. Install them, reopen the terminal, then check again.`}
          </p>
          <table>
            <thead>
              <tr>
                <th>Tool</th>
                <th>Status</th>
                <th>Used for</th>
              </tr>
            </thead>
            <tbody>
              {data.tools.map((t) => (
                <tr key={t.name}>
                  <td>
                    {t.name}
                    {!t.required && <span className="tag">optional</span>}
                  </td>
                  <td>
                    {t.found ? (
                      <span className="ok" title={t.path ?? ""}>{t.version}</span>
                    ) : (
                      <span className={t.required ? "error" : "muted"}>
                        Not found. <code>{t.install_hint}</code>
                      </span>
                    )}
                  </td>
                  <td className="muted">{t.purpose}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="muted small">
            {data.platform} · films are saved in <code>{data.projects_dir}</code>
          </p>
        </>
      )}
    </section>
  );
}

function NewProjectForm({ onCreated }: { onCreated: (p: Project) => void }) {
  const [title, setTitle] = useState("");
  const [logline, setLogline] = useState("");
  const [languages, setLanguages] = useState<Language[]>(["en"]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const p = await api.createProject({ title, logline, languages });
      setTitle("");
      setLogline("");
      setLanguages(["en"]);
      onCreated(p);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <form className="card" onSubmit={submit}>
      <h2>New film</h2>
      <label>
        Title
        <input value={title} onChange={(e) => setTitle(e.target.value)} required maxLength={200} />
      </label>
      <label>
        Logline
        <textarea value={logline} onChange={(e) => setLogline(e.target.value)} rows={3} maxLength={2000} />
      </label>
      <LanguagePicker value={languages} onChange={setLanguages} />
      {error && <p className="error">{error}</p>}
      <button type="submit" disabled={busy || !title.trim() || languages.length === 0}>
        {busy ? "Creating…" : "Create film"}
      </button>
    </form>
  );
}

function ProjectDetail({ id, onBack, onSaved }: { id: string; onBack: () => void; onSaved: () => void }) {
  const project = useAsync<Project>(() => api.getProject(id), [id]);
  const folders = useAsync<FolderStatus[]>(() => api.folders(id), [id]);
  const [draft, setDraft] = useState<Pick<Project, "title" | "logline" | "languages"> | null>(null);
  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState<string | null>(null);

  useEffect(() => {
    if (project.data) {
      const { title, logline, languages } = project.data;
      setDraft({ title, logline, languages });
    }
  }, [project.data]);

  const dirty =
    !!draft &&
    !!project.data &&
    (draft.title !== project.data.title ||
      draft.logline !== project.data.logline ||
      draft.languages.join() !== project.data.languages.join());

  const save = async () => {
    if (!draft) return;
    setSaving(true);
    setSaveError(null);
    try {
      project.setData(await api.updateProject(id, draft));
      onSaved();
    } catch (err) {
      setSaveError((err as Error).message);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="stack">
      <button className="link" onClick={onBack}>
        ← All films
      </button>
      {project.error && <p className="error">{project.error}</p>}
      {draft && project.data && (
        <section className="card">
          <h2>{project.data.title}</h2>
          <label>
            Title
            <input value={draft.title} onChange={(e) => setDraft({ ...draft, title: e.target.value })} maxLength={200} />
          </label>
          <label>
            Logline
            <textarea
              value={draft.logline}
              onChange={(e) => setDraft({ ...draft, logline: e.target.value })}
              rows={3}
              maxLength={2000}
            />
          </label>
          <LanguagePicker value={draft.languages} onChange={(languages) => setDraft({ ...draft, languages })} />
          {saveError && <p className="error">{saveError}</p>}
          <button onClick={save} disabled={!dirty || saving || !draft.title.trim() || draft.languages.length === 0}>
            {saving ? "Saving…" : dirty ? "Save changes" : "Saved"}
          </button>
          <p className="muted small">
            {project.data.scenes.length} scenes · {project.data.characters.length} characters · last saved{" "}
            {new Date(project.data.updated_at).toLocaleString()}
          </p>
        </section>
      )}
      <section className="card">
        <header className="card-head">
          <h2>Project folders</h2>
          <button onClick={folders.reload} disabled={folders.loading}>
            {folders.loading ? "Refreshing…" : "Refresh"}
          </button>
        </header>
        {folders.error && <p className="error">{folders.error}</p>}
        {folders.data && (
          <table>
            <thead>
              <tr>
                <th>Folder</th>
                <th>Files</th>
                <th>For</th>
              </tr>
            </thead>
            <tbody>
              {folders.data.map((f) => (
                <tr key={f.folder}>
                  <td title={f.path}>
                    <code>{f.folder}</code>
                  </td>
                  <td>{f.exists ? f.files : <span className="error">missing</span>}</td>
                  <td className="muted">{f.purpose}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </div>
  );
}

export default function App() {
  const projects = useAsync<Project[]>(api.listProjects, []);
  const [openId, setOpenId] = useState<string | null>(null);

  return (
    <div className="app">
      <header className="top">
        <h1>AI Animation Studio</h1>
        <span className="muted">Step 1: projects and setup</span>
      </header>
      <main>
        {openId ? (
          <ProjectDetail id={openId} onBack={() => setOpenId(null)} onSaved={projects.reload} />
        ) : (
          <div className="grid">
            <div className="stack">
              <section className="card">
                <h2>Films</h2>
                {projects.error && <p className="error">{projects.error}</p>}
                {projects.data?.length === 0 && <p className="muted">No films yet. Create the first one.</p>}
                <ul className="projects">
                  {projects.data?.map((p) => (
                    <li key={p.id}>
                      <button className="project" onClick={() => setOpenId(p.id)}>
                        <strong>{p.title}</strong>
                        <span className="muted small">
                          {p.languages.map((l) => LANGUAGE_NAMES[l]).join(", ")} ·{" "}
                          {new Date(p.updated_at).toLocaleDateString()}
                        </span>
                      </button>
                    </li>
                  ))}
                </ul>
              </section>
              <NewProjectForm
                onCreated={(p) => {
                  projects.reload();
                  setOpenId(p.id);
                }}
              />
            </div>
            <HealthPanel />
          </div>
        )}
      </main>
    </div>
  );
}
