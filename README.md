# HelixForge AI

HelixForge AI is a full-stack, AI-agent-style platform for **safe, in-silico, de novo protein design exploration**. It demonstrates how a genomics/protein-design workflow can be built with a production-oriented architecture: frontend, backend API, database, scheduler/worker, agent orchestration, audit logs, scoring, and safety review.

> Safety scope: this repository is an educational engineering demo. It does not provide wet-lab protocols, synthesis instructions, pathogenic optimization, toxin design, or validated biological claims. All sequence generation and structure scoring are deterministic toy/surrogate methods intended for software architecture evaluation.

## What it solves

Protein design experiments often require multiple disconnected steps: reading sequence context, planning constraints, generating candidates, predicting quality, checking safety, ranking outputs, and writing reports. HelixForge AI turns this into a transparent workflow where each step is modeled as an auditable agent and stored in a database.

## Architecture

- **Frontend**: React + TypeScript + Vite dashboard
- **Backend**: FastAPI REST API
- **Database**: PostgreSQL in Docker, SQLite fallback for local dev
- **Scheduler/Worker**: polling worker that executes queued design jobs
- **Agent pipeline**:
  1. Genome Context Agent
  2. Requirement Planner Agent
  3. Backbone Generator Agent
  4. Folding Surrogate Agent
  5. Fitness Ranking Agent
  6. Safety Review Agent
  7. Report Agent

## Quick start with Docker

```bash
cp .env.example .env
docker compose up --build
```

Open:

- Frontend: http://localhost:5173
- API docs: http://localhost:8000/docs

## Quick start without Docker

Backend:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m app.db.init_db
uvicorn app.main:app --reload --port 8000
```

Worker in another terminal:

```bash
cd backend
source .venv/bin/activate
python -m app.worker
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Example API call

```bash
curl -X POST http://localhost:8000/api/projects \
  -H 'Content-Type: application/json' \
  -d '{
    "name": "Demo enzyme scaffold",
    "description": "Explore a safe hypothetical enzyme-like scaffold",
    "genome_context": "ATGGCCGCTGAACTGCTGAAACCGGCTGCTGCTTAA",
    "target_function": "stable soluble enzyme-like scaffold for educational demo"
  }'
```

Then create a job:

```bash
curl -X POST http://localhost:8000/api/jobs \
  -H 'Content-Type: application/json' \
  -d '{"project_id": 1, "length_min": 72, "length_max": 96, "num_candidates": 8, "constraints": {"soluble": true, "avoid_cysteine": true}}'
```

## Repository layout

```text
backend/    FastAPI app, SQLAlchemy models, worker, agent pipeline
frontend/   React TypeScript dashboard
docs/       Architecture and workflow notes
scripts/    Helper scripts
```

## Tests

```bash
cd backend
pytest
```

## Design principles

- Safety-first: harmful prompts are rejected and every candidate receives a safety score.
- Auditable: every agent emits messages into the `agent_messages` table.
- Reproducible: deterministic seeds make candidate generation repeatable.
- Extensible: each agent is an isolated Python class and can be replaced by real internal models.
