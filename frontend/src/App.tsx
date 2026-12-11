import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Activity, ArrowDownToLine, ArrowUpRight, CheckCircle2, CircleAlert,
  Clock3, Cpu, Layers3, LoaderCircle, LogOut, Plus, RefreshCw,
  Search, ShieldCheck, SlidersHorizontal, TerminalSquare, X, Zap
} from "lucide-react";

type Job = {
  id: string; name: string; task_type: string; payload: Record<string, unknown>;
  status: string; priority: number; attempts: number; max_attempts: number;
  created_at: string; run_at?: string; started_at?: string | null;
  finished_at?: string | null; result?: Record<string, unknown> | null; error?: string | null;
};
type JobLog = { level?: string; message: string; created_at: string };


const API = (
  import.meta.env.VITE_API_URL ||
  (import.meta.env.DEV
    ? "http://127.0.0.1:8000"
    : "https://pulsequeues-api.onrender.com")
).replace(/\/+$/, "");

const statuses = ["all", "queued", "scheduled", "dispatched", "running", "completed", "failed", "cancelled"];

function niceDate(value?: string | null) {
  if (!value) return "—";
  const d = new Date(value);
  return Number.isNaN(d.getTime()) ? value : d.toLocaleString([], { dateStyle: "medium", timeStyle: "short" });
}
function shortId(id: string) { return id.slice(0, 8).toUpperCase(); }
function statusClass(s: string) { return `status status-${s.toLowerCase()}`; }

export default function App() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState("all");
  const [token, setToken] = useState(localStorage.getItem("job_engine_token") || "");
  const [authOpen, setAuthOpen] = useState(false);
  const [createOpen, setCreateOpen] = useState(false);
  const [detail, setDetail] = useState<Job | null>(null);
  const [logs, setLogs] = useState<JobLog[]>([]);
  const [toast, setToast] = useState("");

  const request = useCallback(async (path: string, options: RequestInit = {}) => {
    const headers = new Headers(options.headers);
    if (options.body && !headers.has("Content-Type")) headers.set("Content-Type", "application/json");
    if (token) headers.set("Authorization", `Bearer ${token}`);
    const response = await fetch(`${API}${path}`, { ...options, headers });
    const body = response.status === 204 ? null : await response.json().catch(() => null);
    if (!response.ok) {
      const message = body?.detail || `Request failed (${response.status})`;
      throw new Error(typeof message === "string" ? message : JSON.stringify(message));
    }
    return body;
  }, [token]);

  const refresh = useCallback(async () => {
    setLoading(true); setError("");
    try {
      const data = await request("/jobs/?limit=200");
      setJobs(Array.isArray(data) ? data : []);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not load jobs");
    } finally { setLoading(false); }
  }, [request]);

  useEffect(() => { void refresh(); }, [refresh]);
  useEffect(() => {
    const timer = window.setInterval(() => { void refresh(); }, 7000);
    return () => window.clearInterval(timer);
  }, [refresh]);
  useEffect(() => {
    if (!toast) return;
    const t = window.setTimeout(() => setToast(""), 3200);
    return () => window.clearTimeout(t);
  }, [toast]);

  const visibleJobs = useMemo(() => jobs.filter(j =>
    (filter === "all" || j.status.toLowerCase() === filter) &&
    `${j.name} ${j.task_type} ${j.id}`.toLowerCase().includes(query.toLowerCase())
  ), [jobs, filter, query]);

  const stats = useMemo(() => ({
    total: jobs.length,
    active: jobs.filter(j => ["queued", "scheduled", "dispatched", "running", "retrying"].includes(j.status)).length,
    completed: jobs.filter(j => j.status === "completed").length,
    failed: jobs.filter(j => j.status === "failed").length,
  }), [jobs]);

  async function cancelJob(job: Job) {
    try {
      await request(`/jobs/${job.id}/cancel`, { method: "POST" });
      setToast(`Cancellation requested for ${job.name}`);
      await refresh();
    } catch (e) { setToast(e instanceof Error ? e.message : "Cancel failed"); }
  }

  async function openDetails(job: Job) {
    setDetail(job); setLogs([]);
    try {
      const [fresh, logData] = await Promise.all([
        request(`/jobs/${job.id}`), request(`/jobs/${job.id}/logs`)
      ]);
      setDetail(fresh); setLogs(Array.isArray(logData) ? logData : []);
    } catch (e) { setToast(e instanceof Error ? e.message : "Could not load details"); }
  }

  async function submitJob(form: FormData) {
    const payloadText = String(form.get("payload") || "{}");
    let payload: Record<string, unknown>;
    try { payload = JSON.parse(payloadText); }
    catch { setToast("Payload must be valid JSON"); return; }
    try {
      await request("/jobs/", { method: "POST", body: JSON.stringify({
        name: String(form.get("name")),
        task_type: String(form.get("task_type")),
        payload,
        priority: Number(form.get("priority")),
        max_attempts: Number(form.get("max_attempts")),
        timeout_seconds: Number(form.get("timeout_seconds"))
      })});
      setCreateOpen(false); setToast("Job submitted to the engine"); await refresh();
    } catch (e) { setToast(e instanceof Error ? e.message : "Could not create job"); }
  }

  async function authenticate(form: FormData, mode: "login" | "register") {
    const email = String(form.get("email"));
    const password = String(form.get("password"));
    try {
      if (mode === "register") {
        await request("/auth/register", { method: "POST", body: JSON.stringify({ email, password }) });
      }
      const body = new URLSearchParams({ username: email, password });
      const response = await fetch(`${API}/auth/token`, {
        method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data?.detail || "Authentication failed");
      localStorage.setItem("job_engine_token", data.access_token);
      setToken(data.access_token); setAuthOpen(false); setToast("Signed in successfully");
    } catch (e) { setToast(e instanceof Error ? e.message : "Authentication failed"); }
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand"><div className="brand-mark"><Zap size={19} fill="currentColor"/></div><div><strong>PulseQueue</strong><span>JOB ENGINE</span></div></div>
        <div className="side-label">WORKSPACE</div>
        <button className="nav-item active"><Layers3 size={17}/> Job overview <span className="nav-pip"/></button>
        <button className="nav-item" onClick={() => {setFilter("running");}}><Activity size={17}/> Live execution</button>
        <button className="nav-item" onClick={() => setFilter("failed")}><CircleAlert size={17}/> Failed jobs</button>
        <div className="side-label side-bottom-label">SYSTEM</div>
        <div className="system-card"><span className="pulse-dot"/><div><b>API connection</b><small>{error ? "Connection issue" : "Polling every 7 sec"}</small></div></div>
        <div className="sidebar-footer"><div className="avatar">PQ</div><div className="profile"><b>Local workspace</b><small>{token ? "Authenticated" : "Guest access"}</small></div><button className="icon-button" title={token ? "Sign out" : "Sign in"} onClick={() => token ? (localStorage.removeItem("job_engine_token"), setToken(""), setToast("Signed out")) : setAuthOpen(true)}>{token ? <LogOut size={16}/> : <ShieldCheck size={16}/>}</button></div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="crumb"><span>Workspace</span><b>/</b><strong>Job overview</strong></div>
          <div className="top-actions"><div className="live-tag"><span className="pulse-dot"/> SYSTEM LIVE</div><button className="icon-button" onClick={() => void refresh()} title="Refresh jobs"><RefreshCw size={17}/></button><button className="primary-button" onClick={() => setCreateOpen(true)}><Plus size={17}/> Create job</button></div>
        </header>

        <section className="page-heading">
          <div><div className="eyebrow">DISTRIBUTED PROCESSING PLATFORM</div><h1>Job control center<span>.</span></h1><p>Orchestrate, inspect, and monitor background workloads.</p></div>
          <div className="heading-meta"><span className="meta-icon"><Cpu size={16}/></span><div><b>Engine status</b><small>{error ? "Needs attention" : "Operational"}</small></div></div>
        </section>

        {error && <div className="error-banner"><CircleAlert size={17}/><span>{error}</span><button onClick={() => void refresh()}>Retry</button></div>}
        <section className="metrics-grid">
          <Metric label="Total jobs" value={stats.total} icon={<Layers3 size={18}/>} note="All submitted workloads" color="blue"/>
          <Metric label="In progress" value={stats.active} icon={<Activity size={18}/>} note="Waiting or executing" color="violet"/>
          <Metric label="Completed" value={stats.completed} icon={<CheckCircle2 size={18}/>} note="Successfully processed" color="green"/>
          <Metric label="Failed" value={stats.failed} icon={<CircleAlert size={18}/>} note="Require inspection" color="orange"/>
        </section>

        <section className="panel jobs-panel">
          <div className="panel-header"><div><h2>Workload queue</h2><p>Recent jobs submitted to your execution engine</p></div><div className="panel-tools"><span className="refresh-note"><span className="pulse-dot"/> Auto-refresh</span><button className="outline-button" onClick={() => void refresh()}><RefreshCw size={15}/> Refresh</button></div></div>
          <div className="toolbar"><div className="search-box"><Search size={16}/><input value={query} onChange={e => setQuery(e.target.value)} placeholder="Search job name, type or ID..."/></div><div className="filter-wrap"><SlidersHorizontal size={15}/><select value={filter} onChange={e => setFilter(e.target.value)}>{statuses.map(s => <option key={s} value={s}>{s === "all" ? "All statuses" : s}</option>)}</select></div></div>
          <div className="table-wrap"><table><thead><tr><th>JOB / ID</th><th>TYPE</th><th>STATUS</th><th>PRIORITY</th><th>ATTEMPTS</th><th>CREATED</th><th></th></tr></thead><tbody>
            {loading ? <tr><td colSpan={7} className="empty"><LoaderCircle className="spin" size={22}/>Loading workloads...</td></tr> :
             visibleJobs.length === 0 ? <tr><td colSpan={7} className="empty"><TerminalSquare size={24}/><b>No jobs found</b><span>Submit a workload to see it appear here.</span></td></tr> :
             visibleJobs.map(job => <tr key={job.id} className="job-row" onClick={() => void openDetails(job)}>
              <td><div className="job-name">{job.name}</div><div className="job-id">ID {shortId(job.id)} <span>↗</span></div></td>
              <td><span className="type-pill">{job.task_type}</span></td>
              <td><span className={statusClass(job.status)}><i/>{job.status}</span></td>
              <td><span className="priority"><span className={job.priority <= 3 ? "priority-high" : job.priority >= 8 ? "priority-low" : ""}/>{job.priority}</span></td>
              <td><span className="attempts">{job.attempts}<em> / {job.max_attempts}</em></span></td>
              <td className="date-cell">{niceDate(job.created_at)}</td>
              <td><button className="row-action" title="Inspect job" onClick={e => {e.stopPropagation(); void openDetails(job);}}><ArrowUpRight size={16}/></button></td>
             </tr>)}
          </tbody></table></div>
          <div className="table-footer"><span>Showing <b>{visibleJobs.length}</b> of <b>{jobs.length}</b> jobs</span><span>Powered by <b>FastAPI · Redis Streams · PostgreSQL</b></span></div>
        </section>
        <footer className="footer"><span>PulseQueue <b>v1.0</b></span><span>Distributed Job Scheduling & Execution Engine <i>•</i> Local development</span></footer>
      </main>

      {createOpen && <Modal title="Create a workload" subtitle="Submit a new background task to the queue" onClose={() => setCreateOpen(false)}>
        <form className="modal-form" onSubmit={e => {e.preventDefault(); void submitJob(new FormData(e.currentTarget));}}>
          <label>Job name<input name="name" required maxLength={120} placeholder="e.g. Generate monthly report"/></label>
          <div className="form-grid"><label>Task type<select name="task_type"><option value="echo">Echo</option><option value="sum">Sum</option><option value="uppercase">Uppercase</option><option value="sleep">Sleep / simulate workload</option></select></label><label>Priority (1–10)<input name="priority" type="number" min="1" max="10" defaultValue="5"/></label></div>
          <label>Payload <span className="label-note">JSON object</span><textarea name="payload" rows={4} defaultValue={'{"message":"Hello from PulseQueue"}'} spellCheck={false}/></label>
          <div className="form-grid"><label>Max attempts<input name="max_attempts" type="number" min="1" max="20" defaultValue="4"/></label><label>Timeout (seconds)<input name="timeout_seconds" type="number" min="1" max="3600" defaultValue="300"/></label></div>
          <div className="modal-actions"><button type="button" className="outline-button" onClick={() => setCreateOpen(false)}>Cancel</button><button className="primary-button" type="submit"><Plus size={16}/> Submit job</button></div>
        </form>
      </Modal>}

      {authOpen && <AuthModal onClose={() => setAuthOpen(false)} onSubmit={authenticate}/>}
      {detail && <Modal title="Job inspection" subtitle={`Workload ${shortId(detail.id)} · ${detail.task_type}`} onClose={() => setDetail(null)} wide>
        <div className="detail-status"><span className={statusClass(detail.status)}><i/>{detail.status}</span><span className="detail-full-id">{detail.id}</span>{["queued","scheduled","dispatched","running","retrying"].includes(detail.status) && <button className="danger-button" onClick={() => void cancelJob(detail)}><X size={15}/> Cancel job</button>}</div>
        <div className="detail-grid"><Detail label="Job name" value={detail.name}/><Detail label="Priority" value={`${detail.priority} / 10`}/><Detail label="Attempts" value={`${detail.attempts} / ${detail.max_attempts}`}/><Detail label="Created" value={niceDate(detail.created_at)}/><Detail label="Started" value={niceDate(detail.started_at)}/><Detail label="Finished" value={niceDate(detail.finished_at)}/></div>
        <h3 className="section-mini-title">Payload</h3><pre className="code-box">{JSON.stringify(detail.payload, null, 2)}</pre>
        {detail.result && <><h3 className="section-mini-title">Result</h3><pre className="code-box">{JSON.stringify(detail.result, null, 2)}</pre></>}
        {detail.error && <div className="error-banner detail-error">{detail.error}</div>}
        <h3 className="section-mini-title">Execution logs</h3><div className="logs">{logs.length ? logs.map((l,i)=><div className="log-line" key={i}><span>{niceDate(l.created_at)}</span><b>{l.level || "INFO"}</b><code>{l.message}</code></div>) : <div className="logs-empty">No logs recorded for this job yet.</div>}</div>
      </Modal>}
      {toast && <div className="toast"><CheckCircle2 size={17}/>{toast}</div>}
    </div>
  );
}

function Metric({label,value,icon,note,color}:{label:string;value:number;icon:React.ReactNode;note:string;color:string}) {
  return <div className="metric-card"><div className={`metric-icon ${color}`}>{icon}</div><div className="metric-label">{label}</div><div className="metric-value">{value.toLocaleString()}</div><div className="metric-note">{note}</div></div>;
}
function Modal({title,subtitle,onClose,children,wide=false}:{title:string;subtitle:string;onClose:()=>void;children:React.ReactNode;wide?:boolean}) {
  return <div className="modal-backdrop" onMouseDown={e => {if(e.target===e.currentTarget)onClose();}}><section className={`modal ${wide?"modal-wide":""}`}><header className="modal-header"><div><h2>{title}</h2><p>{subtitle}</p></div><button className="icon-button" onClick={onClose}><X size={18}/></button></header>{children}</section></div>;
}
function Detail({label,value}:{label:string;value:string}) {return <div className="detail-item"><span>{label}</span><b>{value}</b></div>;}
function AuthModal({onClose,onSubmit}:{onClose:()=>void;onSubmit:(f:FormData,m:"login"|"register")=>Promise<void>}) {
  const [mode,setMode]=useState<"login"|"register">("login");
  return <Modal title={mode==="login"?"Sign in":"Create account"} subtitle="Connect your workspace to the job engine" onClose={onClose}>
    <form className="modal-form" onSubmit={e=>{e.preventDefault();void onSubmit(new FormData(e.currentTarget),mode);}}>
      <label>Email<input name="email" type="email" required placeholder="you@example.com"/></label>
      <label>Password<input name="password" type="password" minLength={8} required placeholder="At least 8 characters"/></label>
      <div className="modal-actions"><button type="button" className="text-button" onClick={()=>setMode(mode==="login"?"register":"login")}>{mode==="login"?"Create an account":"Back to sign in"}</button><button className="primary-button" type="submit">{mode==="login"?"Sign in":"Register"}</button></div>
    </form>
  </Modal>;
}
