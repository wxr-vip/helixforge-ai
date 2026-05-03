# AI Agent Workflow

The pipeline is implemented in `backend/app/services/design_agents.py` and orchestrated by `backend/app/services/orchestrator.py`.

## Long-chain reasoning shape

The system uses a long-chain workflow, but each step writes a concise auditable observation instead of exposing private chain-of-thought. The chain is:

```text
request -> safety gate -> context extraction -> spec planning -> candidate generation -> surrogate folding -> scoring -> safety review -> report
```

## Multi-agent collaboration

Each agent owns one responsibility and passes a typed artifact to the next step:

- `GenomeContextAgent` returns composition statistics and context tags.
- `RequirementPlannerAgent` returns length bounds, constraints, seed, and objective weights.
- `BackboneGeneratorAgent` returns candidate sequences.
- `FoldingSurrogateAgent` returns structure summaries.
- `FitnessRankingAgent` returns normalized metrics.
- `SafetyReviewAgent` returns safe/unsafe decisions.
- `ReportAgent` returns human-readable summaries.

## Extension points

Real internal models can be attached behind the same interfaces:

- Replace `BackboneGeneratorAgent.generate` with a protein language model sampler.
- Replace `FoldingSurrogateAgent.predict` with an internal folding service.
- Replace `FitnessRankingAgent.score` with empirical or simulation-based scoring.
- Replace `SafetyReviewAgent.review` with organization-specific policy checks.
