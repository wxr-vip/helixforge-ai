import { useEffect, useMemo, useState } from 'react';
import { Activity, Beaker, BrainCircuit, Database, RefreshCw, ShieldCheck } from 'lucide-react';
import { api } from './api';
import type { Candidate, DashboardStats, JobDetail, Project } from './types';

const defaultGenome = 'ATGGCCGCTGAACTGCTGAAACCGGCTGCTGCTTAA';

function StatCard({ label, value, icon }: { label: string; value: number; icon: React.ReactNode }) {
  return (
    <div className="stat-card">
      <div className="stat-icon">{icon}</div>
      <div>
        <div className="stat-value">{value}</div>
        <div className="stat-label">{label}</div>
      </div>
    </div>
  );
}

function CandidateCard({ candidate }: { candidate: Candidate }) {
  const metadata = useMemo(() => {
    try {
      return JSON.parse(candidate.metadata_json);
    } catch {
      return null;
    }
  }, [candidate.metadata_json]);

  return (
    <div className="candidate-card">
      <div className="candidate-header">
        <div>
          <span className="rank">#{candidate.rank}</span>
          <strong> Score {candidate.score.toFixed(2)}</strong>
        </div>
        <span className="pill safe">Safety {candidate.safety_score.toFixed(2)}</span>
      </div>
      <code className="sequence">{candidate.sequence}</code>
      <p>{candidate.rationale}</p>
      <div className="metric-grid">
        <span>Stability: {candidate.stability_score.toFixed(2)}</span>
        <span>Novelty: {candidate.novelty_score.toFixed(2)}</span>
        <span>{candidate.structure_summary}</span>
      </div>
      {metadata?.safety?.reasons && <small>{metadata.safety.reasons.join(' ')}</small>}
    </div>
  );
}

export default function App() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState<number | null>(null);
  const [jobId, setJobId] = useState<number | null>(null);
  const [jobDetail, setJobDetail] = useState<JobDetail | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [form, setForm] = useState({
    name: 'Soluble scaffold demo',
    description: 'Safe educational in-silico design run',
    genome_context: defaultGenome,
    target_function: 'stable soluble enzyme-like scaffold for educational demo'
  });
  const [jobForm, setJobForm] = useState({ length_min: 72, length_max: 96, num_candidates: 8 });

  async function refresh() {
    setError(null);
    const [nextStats, nextProjects] = await Promise.all([api.dashboard(), api.listProjects()]);
    setStats(nextStats);
    setProjects(nextProjects);
    if (!selectedProjectId && nextProjects.length > 0) setSelectedProjectId(nextProjects[0].id);
    if (jobId) setJobDetail(await api.getJob(jobId));
  }

  useEffect(() => {
    refresh().catch((err) => setError(err.message));
  }, []);

  useEffect(() => {
    if (!jobId) return;
    const handle = window.setInterval(() => {
      api.getJob(jobId).then(setJobDetail).catch((err) => setError(err.message));
      api.dashboard().then(setStats).catch(() => undefined);
    }, 2500);
    return () => window.clearInterval(handle);
  }, [jobId]);

  async function createProject() {
    setLoading(true);
    setError(null);
    try {
      const project = await api.createProject(form);
      setSelectedProjectId(project.id);
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setLoading(false);
    }
  }

  async function launchJob() {
    if (!selectedProjectId) {
      setError('Create or select a project first.');
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const job = await api.createJob({
        project_id: selectedProjectId,
        ...jobForm,
        constraints: { soluble: true, avoid_cysteine: true }
      });
      setJobId(job.id);
      setJobDetail(await api.getJob(job.id));
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setLoading(false);
    }
  }

  return (
    <main>
      <section className="hero">
        <div>
          <p className="eyebrow">Safe AI-agent infrastructure for protein design exploration</p>
          <h1>HelixForge AI</h1>
          <p className="subtitle">
            A full-stack genomics/protein-design platform with React, FastAPI, PostgreSQL, scheduler worker,
            auditable multi-agent orchestration, safety checks, and ranked in-silico candidates.
          </p>
        </div>
        <button className="secondary" onClick={() => refresh()}>
          <RefreshCw size={16} /> Refresh
        </button>
      </section>

      {stats && (
        <section className="stats-grid">
          <StatCard label="Projects" value={stats.projects} icon={<Database size={22} />} />
          <StatCard label="Jobs" value={stats.jobs} icon={<Activity size={22} />} />
          <StatCard label="Completed" value={stats.completed} icon={<ShieldCheck size={22} />} />
          <StatCard label="Candidates" value={stats.candidates} icon={<Beaker size={22} />} />
        </section>
      )}

      {error && <div className="error">{error}</div>}

      <section className="layout">
        <div className="panel">
          <h2>Create project</h2>
          <label>
            Project name
            <input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
          </label>
          <label>
            Description
            <input value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
          </label>
          <label>
            Genome/protein context
            <textarea value={form.genome_context} onChange={(e) => setForm({ ...form, genome_context: e.target.value })} rows={5} />
          </label>
          <label>
            Target function
            <textarea value={form.target_function} onChange={(e) => setForm({ ...form, target_function: e.target.value })} rows={3} />
          </label>
          <button onClick={createProject} disabled={loading}>{loading ? 'Working...' : 'Create project'}</button>
        </div>

        <div className="panel">
          <h2>Launch design job</h2>
          <label>
            Project
            <select value={selectedProjectId ?? ''} onChange={(e) => setSelectedProjectId(Number(e.target.value))}>
              <option value="" disabled>Select project</option>
              {projects.map((project) => <option key={project.id} value={project.id}>{project.name}</option>)}
            </select>
          </label>
          <div className="three-cols">
            <label>Min length<input type="number" value={jobForm.length_min} onChange={(e) => setJobForm({ ...jobForm, length_min: Number(e.target.value) })} /></label>
            <label>Max length<input type="number" value={jobForm.length_max} onChange={(e) => setJobForm({ ...jobForm, length_max: Number(e.target.value) })} /></label>
            <label>Candidates<input type="number" value={jobForm.num_candidates} onChange={(e) => setJobForm({ ...jobForm, num_candidates: Number(e.target.value) })} /></label>
          </div>
          <button onClick={launchJob} disabled={loading || !selectedProjectId}>
            <BrainCircuit size={16} /> Launch agent pipeline
          </button>
          <p className="note">Jobs are queued and executed by the worker. The UI polls status automatically.</p>
        </div>
      </section>

      {jobDetail && (
        <section className="results">
          <div className="panel wide">
            <div className="candidate-header">
              <h2>Job #{jobDetail.job.id}: {jobDetail.job.status}</h2>
              <span className={`pill ${jobDetail.job.status}`}>{jobDetail.job.status}</span>
            </div>
            {jobDetail.job.error_message && <div className="error">{jobDetail.job.error_message}</div>}
            {jobDetail.job.report && <p className="report">{jobDetail.job.report}</p>}
            <h3>Ranked candidates</h3>
            <div className="candidate-list">
              {jobDetail.candidates.map((candidate) => <CandidateCard key={candidate.id} candidate={candidate} />)}
              {jobDetail.candidates.length === 0 && <p className="note">No candidates yet. The worker may still be processing.</p>}
            </div>
          </div>

          <div className="panel audit">
            <h2>Agent audit trail</h2>
            {jobDetail.messages.map((message) => (
              <div className="message" key={message.id}>
                <strong>{message.agent_name}</strong>
                <p>{message.content}</p>
              </div>
            ))}
          </div>
        </section>
      )}
    </main>
  );
}
