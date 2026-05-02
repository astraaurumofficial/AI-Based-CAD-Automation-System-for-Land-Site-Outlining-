import uuid
from sqlalchemy import Column, String, Float, Boolean, ForeignKey, JSON, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import Base, TimestampMixin


class PipelineType(Base, TimestampMixin):
    __tablename__ = "pipeline_types"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(200), nullable=False, unique=True)
    code = Column(String(50), nullable=False, unique=True)
    description = Column(Text)
    cad_layer_name = Column(String(100), nullable=False)
    cad_color_index = Column(String(20))
    cad_line_type = Column(String(50), default="CONTINUOUS")
    cad_line_weight = Column(Float, default=0.25)
    min_buffer_zone_m = Column(Float, default=0.0)
    is_public = Column(Boolean, default=True, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    pipelines = relationship("Pipeline", back_populates="pipeline_type")


class Pipeline(Base, TimestampMixin):
    __tablename__ = "pipelines"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(300))
    reference_id = Column(String(100))
    coordinates = Column(JSON, nullable=False)
    depth_m = Column(Float)
    diameter_mm = Column(Float)
    owning_authority = Column(String(300))
    is_active = Column(Boolean, default=True, nullable=False)
    site_id = Column(UUID(as_uuid=True), ForeignKey("sites.id"), nullable=False)
    pipeline_type_id = Column(UUID(as_uuid=True), ForeignKey("pipeline_types.id"), nullable=False)
    site = relationship("Site", back_populates="pipelines")
    pipeline_type = relationship("PipelineType", back_populates="pipelines")
