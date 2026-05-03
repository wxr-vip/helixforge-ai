from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ProjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    description: Optional[str] = None
    genome_context: str = Field(min_length=6, max_length=20000)
    target_function: str = Field(min_length=4, max_length=2000)


class ProjectRead(BaseModel):
    id: int
    name: str
    description: Optional[str]
    genome_context: str
    target_function: str
    created_at: datetime

    model_config = {"from_attributes": True}


class JobCreate(BaseModel):
    project_id: int
    length_min: int = Field(default=64, ge=30, le=300)
    length_max: int = Field(default=120, ge=30, le=300)
    num_candidates: int = Field(default=8, ge=1, le=32)
    constraints: Dict[str, Any] = Field(default_factory=dict)


class JobRead(BaseModel):
    id: int
    project_id: int
    status: str
    length_min: int
    length_max: int
    num_candidates: int
    constraints_json: str
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    error_message: Optional[str]
    report: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class CandidateRead(BaseModel):
    id: int
    job_id: int
    rank: int
    sequence: str
    score: float
    stability_score: float
    novelty_score: float
    safety_score: float
    structure_summary: str
    rationale: str
    metadata_json: str
    created_at: datetime

    model_config = {"from_attributes": True}


class AgentMessageRead(BaseModel):
    id: int
    job_id: int
    agent_name: str
    role: str
    content: str
    created_at: datetime

    model_config = {"from_attributes": True}


class DashboardStats(BaseModel):
    projects: int
    jobs: int
    queued: int
    running: int
    completed: int
    rejected: int
    failed: int
    candidates: int


class JobDetail(BaseModel):
    job: JobRead
    candidates: List[CandidateRead]
    messages: List[AgentMessageRead]
