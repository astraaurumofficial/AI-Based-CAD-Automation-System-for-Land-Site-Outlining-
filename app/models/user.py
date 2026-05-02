import uuid
import enum
from sqlalchemy import Column, String, Boolean, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import Base, TimestampMixin


class UserRole(str, enum.Enum):
    SURVEY_ENGINEER = "survey_engineer"
    GOVERNMENT_AUTHORITY = "government_authority"
    LAND_DEVELOPER = "land_developer"
    CAD_OPERATOR = "cad_operator"
    ADMIN = "admin"


class User(Base, TimestampMixin):
    __tablename__ = "users"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.CAD_OPERATOR)
    is_active = Column(Boolean, default=True, nullable=False)
    jobs = relationship("ProcessingJob", back_populates="user")
    sites = relationship("Site", back_populates="created_by")
