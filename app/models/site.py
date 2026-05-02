import uuid
import enum
from sqlalchemy import Column, String, Float, Text, ForeignKey, JSON, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import Base, TimestampMixin


class SiteStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    NEEDS_CLARIFICATION = "needs_clarification"
    COMPLETED = "completed"
    FAILED = "failed"


class Site(Base, TimestampMixin):
    __tablename__ = "sites"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    district = Column(String(100))
    taluk = Column(String(100))
    survey_number = Column(String(100))
    area_sqm = Column(Float)
    land_usage_code = Column(String(100)) # e.g. RESIDENTIAL, INDUSTRIAL, CRZ
    sketch_file_path = Column(String(500))
    sketch_original_filename = Column(String(255))
    extracted_geometry = Column(JSON)
    annotations = Column(JSON)
    status = Column(Enum(SiteStatus), default=SiteStatus.PENDING, nullable=False)
    created_by_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_by = relationship("User", back_populates="sites")
    jobs = relationship("ProcessingJob", back_populates="site", lazy="selectin")
    pipelines = relationship("Pipeline", back_populates="site")
