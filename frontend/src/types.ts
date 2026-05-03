export type Project = {
  id: number;
  name: string;
  description?: string | null;
  genome_context: string;
  target_function: string;
  created_at: string;
};

export type DesignJob = {
  id: number;
  project_id: number;
  status: string;
  length_min: number;
  length_max: number;
  num_candidates: number;
  constraints_json: string;
  started_at?: string | null;
  completed_at?: string | null;
  error_message?: string | null;
  report?: string | null;
  created_at: string;
};

export type Candidate = {
  id: number;
  job_id: number;
  rank: number;
  sequence: string;
  score: number;
  stability_score: number;
  novelty_score: number;
  safety_score: number;
  structure_summary: string;
  rationale: string;
  metadata_json: string;
  created_at: string;
};

export type AgentMessage = {
  id: number;
  job_id: number;
  agent_name: string;
  role: string;
  content: string;
  created_at: string;
};

export type JobDetail = {
  job: DesignJob;
  candidates: Candidate[];
  messages: AgentMessage[];
};

export type DashboardStats = {
  projects: number;
  jobs: number;
  queued: number;
  running: number;
  completed: number;
  rejected: number;
  failed: number;
  candidates: number;
};
