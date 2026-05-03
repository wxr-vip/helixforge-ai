import type { DashboardStats, JobDetail, Project, DesignJob } from './types';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(init?.headers || {}) },
    ...init
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || `Request failed: ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  dashboard: () => request<DashboardStats>('/api/dashboard'),
  listProjects: () => request<Project[]>('/api/projects'),
  createProject: (payload: {
    name: string;
    description?: string;
    genome_context: string;
    target_function: string;
  }) => request<Project>('/api/projects', { method: 'POST', body: JSON.stringify(payload) }),
  createJob: (payload: {
    project_id: number;
    length_min: number;
    length_max: number;
    num_candidates: number;
    constraints: Record<string, unknown>;
  }) => request<DesignJob>('/api/jobs', { method: 'POST', body: JSON.stringify(payload) }),
  getJob: (id: number) => request<JobDetail>(`/api/jobs/${id}`)
};
