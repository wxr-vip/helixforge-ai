import json
from app.db.models import DesignJob, Project
from app.db.session import SessionLocal
from app.db.init_db import init_db


def seed() -> None:
    init_db()
    db = SessionLocal()
    try:
        project = Project(
            name="Demo soluble scaffold",
            description="Safe educational demo project",
            genome_context="ATGGCCGCTGAACTGCTGAAACCGGCTGCTGCTTAA",
            target_function="stable soluble enzyme-like scaffold for educational demo",
        )
        db.add(project)
        db.commit()
        db.refresh(project)
        job = DesignJob(
            project_id=project.id,
            length_min=72,
            length_max=96,
            num_candidates=8,
            constraints_json=json.dumps({"soluble": True, "avoid_cysteine": True}),
        )
        db.add(job)
        db.commit()
        print(f"Seeded project_id={project.id}, job_id={job.id}")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
