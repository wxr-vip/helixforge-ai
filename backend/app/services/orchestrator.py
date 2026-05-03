import json
from dataclasses import asdict
from typing import Dict, List

from sqlalchemy.orm import Session

from app.db.models import AgentMessage, Candidate, DesignJob, JobStatus, Project
from app.services.design_agents import (
    BackboneGeneratorAgent,
    FoldingSurrogateAgent,
    FitnessRankingAgent,
    GenomeContextAgent,
    ReportAgent,
    RequirementPlannerAgent,
    SafetyReviewAgent,
)


class DbAgentLogger:
    def __init__(self, db: Session, job_id: int):
        self.db = db
        self.job_id = job_id

    def log(self, agent_name: str, content: str) -> None:
        self.db.add(AgentMessage(job_id=self.job_id, agent_name=agent_name, role="assistant", content=content))
        self.db.commit()


class DesignOrchestrator:
    def __init__(self, db: Session):
        self.db = db
        self.context_agent = GenomeContextAgent()
        self.planner_agent = RequirementPlannerAgent()
        self.generator_agent = BackboneGeneratorAgent()
        self.folding_agent = FoldingSurrogateAgent()
        self.ranking_agent = FitnessRankingAgent()
        self.safety_agent = SafetyReviewAgent()
        self.report_agent = ReportAgent()

    def run_job(self, job: DesignJob) -> None:
        project = self.db.get(Project, job.project_id)
        if project is None:
            raise ValueError(f"Project {job.project_id} not found")

        logger = DbAgentLogger(self.db, job.id)
        constraints: Dict = json.loads(job.constraints_json or "{}")

        context = self.context_agent.analyze(project.genome_context, logger)
        spec = self.planner_agent.plan(
            target_function=project.target_function,
            context=context,
            length_min=job.length_min,
            length_max=job.length_max,
            num_candidates=job.num_candidates,
            constraints=constraints,
            logger=logger,
        )
        sequences = self.generator_agent.generate(spec, logger)
        structures = self.folding_agent.predict(sequences, logger)
        artifacts = self.ranking_agent.score(sequences, structures, spec, logger)
        safe_artifacts = self.safety_agent.review(artifacts, logger)
        report = self.report_agent.summarize(safe_artifacts, spec, logger)

        for rank, artifact in enumerate(safe_artifacts, start=1):
            self.db.add(
                Candidate(
                    job_id=job.id,
                    rank=rank,
                    sequence=artifact.sequence,
                    score=artifact.metrics["total"],
                    stability_score=artifact.metrics["stability"],
                    novelty_score=artifact.metrics["novelty"],
                    safety_score=artifact.safety["score"],
                    structure_summary=artifact.structure["summary"],
                    rationale=artifact.rationale,
                    metadata_json=json.dumps(
                        {
                            "metrics": artifact.metrics,
                            "structure": artifact.structure,
                            "safety": artifact.safety,
                            "metadata": artifact.metadata,
                            "spec": asdict(spec),
                        },
                        sort_keys=True,
                    ),
                )
            )

        job.report = report
        job.status = JobStatus.COMPLETED.value
        self.db.commit()
