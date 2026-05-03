from datetime import datetime
from enum import Enum

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.db.session import Base


class JobStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    REJECTED = "rejected"


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(160), nullable=False)
    description = Column(Text, nullable=True)
    genome_context = Column(Text, nullable=False)
    target_function = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    jobs = relationship("DesignJob", back_populates="project", cascade="all, delete-orphan")


class DesignJob(Base):
    __tablename__ = "design_jobs"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    status = Column(String(32), default=JobStatus.QUEUED.value, nullable=False, index=True)
    length_min = Column(Integer, default=64, nullable=False)
    length_max = Column(Integer, default=120, nullable=False)
    num_candidates = Column(Integer, default=8, nullable=False)
    constraints_json = Column(Text, default="{}", nullable=False)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
    report = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="jobs")
    candidates = relationship("Candidate", back_populates="job", cascade="all, delete-orphan")
    messages = relationship("AgentMessage", back_populates="job", cascade="all, delete-orphan")


class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("design_jobs.id"), nullable=False, index=True)
    rank = Column(Integer, nullable=False)
    sequence = Column(Text, nullable=False)
    score = Column(Float, nullable=False)
    stability_score = Column(Float, nullable=False)
    novelty_score = Column(Float, nullable=False)
    safety_score = Column(Float, nullable=False)
    structure_summary = Column(Text, nullable=False)
    rationale = Column(Text, nullable=False)
    metadata_json = Column(Text, default="{}", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    job = relationship("DesignJob", back_populates="candidates")


class AgentMessage(Base):
    __tablename__ = "agent_messages"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("design_jobs.id"), nullable=False, index=True)
    agent_name = Column(String(128), nullable=False)
    role = Column(String(32), default="assistant", nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    job = relationship("DesignJob", back_populates="messages")
