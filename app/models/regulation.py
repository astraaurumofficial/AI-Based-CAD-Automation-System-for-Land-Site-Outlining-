import uuid
import enum
from sqlalchemy import Column, String, Text, Boolean, ForeignKey, JSON, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import Base, TimestampMixin


class RegulationScope(str, enum.Enum):
    NATIONAL = "national"
    STATE = "state"
    DISTRICT = "district"
    LOCAL = "local"


class RegulationCategory(Base, TimestampMixin):
    __tablename__ = "regulation_categories"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(200), nullable=False, unique=True)
    description = Column(Text)
    icon = Column(String(50))
    is_active = Column(Boolean, default=True, nullable=False)
    regulations = relationship("Regulation", back_populates="category")


class Regulation(Base, TimestampMixin):
    __tablename__ = "regulations"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code = Column(String(100), unique=True, nullable=False, index=True)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=False)
    scope = Column(Enum(RegulationScope), nullable=False, default=RegulationScope.STATE)
    applicable_districts = Column(JSON)
    applicable_taluks = Column(JSON)
    constraint_parameters = Column(JSON, nullable=False, default=dict)
    conflicts_with = Column(JSON, default=list)
    authority = Column(String(300))
    reference_document = Column(String(500))
    effective_date = Column(String(20))
    is_active = Column(Boolean, default=True, nullable=False)
    category_id = Column(UUID(as_uuid=True), ForeignKey("regulation_categories.id"))
    category = relationship("RegulationCategory", back_populates="regulations")
