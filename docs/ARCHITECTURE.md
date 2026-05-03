# Architecture

HelixForge AI is organized around asynchronous design jobs. The API receives user requests, stores them as queued jobs, and the worker executes the multi-agent design pipeline. Every agent output is persisted as an `AgentMessage` so the user can inspect the chain of decisions without exposing private model reasoning.

## Components

## Frontend

The frontend is a React single-page application with three main panels:

- Project creator
- Job launcher and status viewer
- Candidate ranking table with agent audit trail

## API

The FastAPI service exposes REST endpoints under `/api`:

- `POST /api/projects`
- `GET /api/projects`
- `POST /api/jobs`
- `GET /api/jobs/{job_id}`
- `GET /api/jobs/{job_id}/candidates`
- `GET /api/jobs/{job_id}/messages`
- `GET /api/dashboard`

## Database

The database stores projects, design jobs, generated candidates, and agent messages. PostgreSQL is used in Docker. SQLite is supported for lightweight local development.

## Worker and scheduler

The worker polls for queued jobs, locks one job at a time, updates status transitions, runs the orchestrator, writes candidates, and stores final reports. In production this can be replaced with Celery, Temporal, Prefect, Airflow, or a Kubernetes queue.

## Agent flow

1. **Genome Context Agent** extracts safe high-level composition features from DNA/protein-like input.
2. **Requirement Planner Agent** converts user goals into a bounded design spec.
3. **Backbone Generator Agent** creates deterministic hypothetical amino-acid candidates.
4. **Folding Surrogate Agent** estimates secondary-structure tendencies using transparent heuristics.
5. **Fitness Ranking Agent** scores stability, solubility, novelty, and constraint fit.
6. **Safety Review Agent** rejects disallowed requests and flags unsafe candidates.
7. **Report Agent** explains the ranking and limitations.

## Safety model

The repository intentionally avoids wet-lab instructions and validated biological claims. The safety layer blocks disallowed intent keywords and records candidate-level review outputs. Generated sequences are for software demonstration only.
