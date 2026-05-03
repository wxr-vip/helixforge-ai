import time
from datetime import datetime

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.models import DesignJob, JobStatus
from app.db.session import SessionLocal
from app.services.orchestrator import DesignOrchestrator

settings = get_settings()


def claim_next_job(db: Session):
    job = (
        db.query(DesignJob)
        .filter(DesignJob.status == JobStatus.QUEUED.value)
        .order_by(DesignJob.created_at.asc())
        .first()
    )
    if job is None:
        return None
    job.status = JobStatus.RUNNING.value
    job.started_at = datetime.utcnow()
    db.commit()
    db.refresh(job)
    return job


def run_once() -> bool:
    db = SessionLocal()
    try:
        job = claim_next_job(db)
        if job is None:
            return False
        orchestrator = DesignOrchestrator(db)
        try:
            orchestrator.run_job(job)
            job.completed_at = datetime.utcnow()
            job.status = JobStatus.COMPLETED.value
            db.commit()
            print(f"completed job {job.id}", flush=True)
        except ValueError as exc:
            job.status = JobStatus.REJECTED.value if "Safety gate" in str(exc) else JobStatus.FAILED.value
            job.error_message = str(exc)
            job.completed_at = datetime.utcnow()
            db.commit()
            print(f"job {job.id} ended with {job.status}: {exc}", flush=True)
        except Exception as exc:  # pragma: no cover
            job.status = JobStatus.FAILED.value
            job.error_message = str(exc)
            job.completed_at = datetime.utcnow()
            db.commit()
            print(f"job {job.id} failed: {exc}", flush=True)
        return True
    finally:
        db.close()


def main() -> None:
    print("HelixForge worker started", flush=True)
    while True:
        did_work = run_once()
        if not did_work:
            time.sleep(settings.worker_poll_seconds)


if __name__ == "__main__":
    main()
