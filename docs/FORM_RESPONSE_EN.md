# Application-form description

Project: HelixForge AI, a safe AI-agent platform for in-silico de novo protein design exploration.

Core pain point: early-stage protein design workflows are fragmented. Researchers often switch between scripts, notebooks, databases, and manual reports for sequence context analysis, constraint planning, candidate generation, scoring, safety review, and experiment tracking. This causes poor reproducibility, weak auditability, and slow iteration.

Solution: HelixForge AI provides an end-to-end full-stack system. The frontend lets users create design projects, submit jobs, observe status, inspect ranked candidates, and review the agent audit trail. The FastAPI backend exposes project/job/candidate APIs. PostgreSQL stores projects, jobs, candidate sequences, metrics, and every agent message. A standalone worker polls queued jobs and runs the design pipeline asynchronously.

Core logic flow: the platform uses a multi-agent long-chain workflow. A Safety Gate first checks user intent. The Genome Context Agent extracts high-level context features from DNA/protein-like input. The Requirement Planner Agent turns goals into bounded specs. The Backbone Generator Agent creates hypothetical candidate sequences. The Folding Surrogate Agent estimates secondary-structure tendencies. The Fitness Ranking Agent scores stability, solubility, novelty, and constraint fit. The Safety Review Agent blocks unsafe outputs. The Report Agent summarizes limitations and ranking rationale.

Engineering highlights: React + TypeScript frontend, FastAPI backend, SQLAlchemy ORM, PostgreSQL, Docker Compose, asynchronous worker, deterministic reproducibility, audit logs, REST APIs, typed schemas, test coverage, and modular agent interfaces that can later connect to internal protein language models or folding services.

Safety boundary: the project is designed as safe in-silico educational infrastructure. It does not provide wet-lab protocols, synthesis instructions, pathogen optimization, toxin design, or validated biological claims.
