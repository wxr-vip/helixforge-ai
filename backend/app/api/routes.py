import json
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db.models import AgentMessage, Candidate, DesignJob, JobStatus, Project
from app.db.session import get_db
from app.schemas import (
    AgentMessageRead,
    CandidateRead,
    DashboardStats,
    JobCreate,
    JobDetail,
    JobRead,
    ProjectCreate,
    ProjectRead,
)
from app.services.safety import review_text

router = APIRouter(prefix="/api")


@router.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "helixforge-ai"}


@router.post("/projects", response_model=ProjectRead)
def create_project(payload: ProjectCreate, db: Session = Depends(get_db)):
    safety = review_text([payload.description or "", payload.genome_context, payload.target_function])
    if not safety.safe:
        raise HTTPException(status_code=400, detail={"message": "Request rejected by safety gate", "reasons": safety.reasons})
    project = Project(
        name=payload.name,
        description=payload.description,
        genome_context=payload.genome_context,
        target_function=payload.target_function,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@router.get("/projects", response_model=List[ProjectRead])
def list_projects(db: Session = Depends(get_db)):
    return db.query(Project).order_by(Project.created_at.desc()).all()


@router.get("/projects/{project_id}", response_model=ProjectRead)
def get_project(project_id: int, db: Session = Depends(get_db)):
    project = db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.post("/jobs", response_model=JobRead)
def create_job(payload: JobCreate, db: Session = Depends(get_db)):
    project = db.get(Project, payload.project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    if payload.length_min > payload.length_max:
        raise HTTPException(status_code=422, detail="length_min must be <= length_max")
    job = DesignJob(
        project_id=payload.project_id,
        length_min=payload.length_min,
        length_max=payload.length_max,
        num_candidates=payload.num_candidates,
        constraints_json=json.dumps(payload.constraints, sort_keys=True),
        status=JobStatus.QUEUED.value,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


@router.get("/jobs/{job_id}", response_model=JobDetail)
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = db.get(DesignJob, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    candidates = db.query(Candidate).filter(Candidate.job_id == job_id).order_by(Candidate.rank.asc()).all()
    messages = db.query(AgentMessage).filter(AgentMessage.job_id == job_id).order_by(AgentMessage.created_at.asc()).all()
    return JobDetail(job=job, candidates=candidates, messages=messages)


@router.get("/jobs/{job_id}/candidates", response_model=List[CandidateRead])
def list_candidates(job_id: int, db: Session = Depends(get_db)):
    return db.query(Candidate).filter(Candidate.job_id == job_id).order_by(Candidate.rank.asc()).all()


@router.get("/jobs/{job_id}/messages", response_model=List[AgentMessageRead])
def list_messages(job_id: int, db: Session = Depends(get_db)):
    return db.query(AgentMessage).filter(AgentMessage.job_id == job_id).order_by(AgentMessage.created_at.asc()).all()


@router.get("/dashboard", response_model=DashboardStats)
def dashboard(db: Session = Depends(get_db)):
    def count(model):
        return db.query(func.count(model.id)).scalar() or 0

    def count_status(status: str):
        return db.query(func.count(DesignJob.id)).filter(DesignJob.status == status).scalar() or 0

    return DashboardStats(
        projects=count(Project),
        jobs=count(DesignJob),
        queued=count_status(JobStatus.QUEUED.value),
        running=count_status(JobStatus.RUNNING.value),
        completed=count_status(JobStatus.COMPLETED.value),
        rejected=count_status(JobStatus.REJECTED.value),
        failed=count_status(JobStatus.FAILED.value),
        candidates=count(Candidate),
    )
