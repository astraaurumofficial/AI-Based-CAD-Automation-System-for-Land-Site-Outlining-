import uuid
from sqlalchemy import Column, String, Boolean, JSON, Text
from sqlalchemy.dialects.postgresql import UUID
from .base import Base, TimestampMixin


class LandUsageRestriction(Base, TimestampMixin):
    __tablename__ = "land_usage_restrictions"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(300), nullable=False)
    code = Column(String(100), nullable=False, unique=True, index=True)
    description = Column(Text)
    applicable_districts = Column(JSON)
    applicable_taluks = Column(JSON)
    restriction_parameters = Column(JSON, nullable=False, default=dict)
    zone_polygon = Column(JSON)
    cad_layer_name = Column(String(100))
    cad_hatch_pattern = Column(String(50))
    cad_color_index = Column(String(20))
    authority = Column(String(300))
    reference_document = Column(String(500))
    is_active = Column(Boolean, default=True, nullable=False)
