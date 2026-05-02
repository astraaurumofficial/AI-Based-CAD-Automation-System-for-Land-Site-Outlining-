import uuid
import enum
from sqlalchemy import Column, String, Text, JSON, ForeignKey, Integer, Enum, Float
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import Base, TimestampMixin


class JobStatus(str, enum.Enum):
    QUEUED = "queued"
    EXTRACTING_GEOMETRY = "extracting_geometry"
    APPLYING_CONSTRAINTS = "applying_constraints"
    AWAITING_CLARIFICATION = "awaiting_clarification"
    GENERATING_CAD = "generating_cad"
    COMPLETED = "completed"
    FAILED = "failed"


class ProcessingJob(Base, TimestampMixin):
    __tablename__ = "processing_jobs"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    status = Column(Enum(JobStatus), default=JobStatus.QUEUED, nullable=False, index=True)
    extracted_geometry = Column(JSON)
    constraint_violations = Column(JSON)
    clarification_questions = Column(JSON)
    clarification_answers = Column(JSON)
    output_pdf_path = Column(String(500))
    output_dxf_path = Column(String(500))
    output_dwg_path = Column(String(500))
    output_step_path = Column(String(500))
    conversation_history = Column(JSON, default=list)
    processing_time_sec = Column(Float)
    error_message = Column(Text)
    progress_percent = Column(Integer, default=0)
    site_id = Column(UUID(as_uuid=True), ForeignKey("sites.id"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    site = relationship("Site", back_populates="jobs")
    user = relationship("User", back_populates="jobs")
