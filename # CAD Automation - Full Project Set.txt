# CAD Automation - Full Project Setup Script
# Run this from D:\day1 with: .\setup.ps1

$base = "D:\day1"
Set-Location $base

# Create folder structure
$folders = @(
    "app\api",
    "app\models",
    "app\ai",
    "app\cad",
    "app\services",
    "alembic\versions",
    "uploads",
    "outputs"
)
foreach ($f in $folders) {
    New-Item -ItemType Directory -Force -Path "$base\$f" | Out-Null
}
Write-Host "Folders created." -ForegroundColor Green

# ── app\__init__.py ───────────────────────────────────────────────────────────
Set-Content "$base\app\__init__.py" ""

# ── app\api\__init__.py ───────────────────────────────────────────────────────
Set-Content "$base\app\api\__init__.py" "from . import auth, regulations, pipeline_types, sites"

# ── app\models\__init__.py ────────────────────────────────────────────────────
Set-Content "$base\app\models\__init__.py" @'
from .base import Base
from .user import User
from .site import Site
from .regulation import Regulation, RegulationCategory
from .pipeline import Pipeline, PipelineType
from .land_usage import LandUsageRestriction
from .job import ProcessingJob

__all__ = [
    "Base", "User", "Site", "Regulation", "RegulationCategory",
    "Pipeline", "PipelineType", "LandUsageRestriction", "ProcessingJob"
]
'@

# ── app\models\base.py ────────────────────────────────────────────────────────
Set-Content "$base\app\models\base.py" @'
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import Column, DateTime, func


class Base(DeclarativeBase):
    pass


class TimestampMixin:
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
'@

# ── app\models\user.py ────────────────────────────────────────────────────────
Set-Content "$base\app\models\user.py" @'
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
'@

# ── app\models\site.py ────────────────────────────────────────────────────────
Set-Content "$base\app\models\site.py" @'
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
    sketch_file_path = Column(String(500))
    sketch_original_filename = Column(String(255))
    extracted_geometry = Column(JSON)
    annotations = Column(JSON)
    status = Column(Enum(SiteStatus), default=SiteStatus.PENDING, nullable=False)
    created_by_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_by = relationship("User", back_populates="sites")
    jobs = relationship("ProcessingJob", back_populates="site")
    pipelines = relationship("Pipeline", back_populates="site")
'@

# ── app\models\regulation.py ──────────────────────────────────────────────────
Set-Content "$base\app\models\regulation.py" @'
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
'@

# ── app\models\pipeline.py ────────────────────────────────────────────────────
Set-Content "$base\app\models\pipeline.py" @'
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
'@

# ── app\models\land_usage.py ──────────────────────────────────────────────────
Set-Content "$base\app\models\land_usage.py" @'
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
'@

# ── app\models\job.py ─────────────────────────────────────────────────────────
Set-Content "$base\app\models\job.py" @'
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
    conversation_history = Column(JSON, default=list)
    processing_time_sec = Column(Float)
    error_message = Column(Text)
    progress_percent = Column(Integer, default=0)
    site_id = Column(UUID(as_uuid=True), ForeignKey("sites.id"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    site = relationship("Site", back_populates="jobs")
    user = relationship("User", back_populates="jobs")
'@

# ── app\config.py ─────────────────────────────────────────────────────────────
Set-Content "$base\app\config.py" @'
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    APP_NAME: str = "CAD Automation API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    DATABASE_URL: str = "postgresql+asyncpg://cad_user:password@localhost:5432/cad_automation"
    SECRET_KEY: str = "change-this-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480
    ANTHROPIC_API_KEY: str = ""
    UPLOAD_DIR: str = "./uploads"
    OUTPUT_DIR: str = "./outputs"
    MAX_UPLOAD_SIZE_MB: int = 50
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
'@

# ── app\database.py ───────────────────────────────────────────────────────────
Set-Content "$base\app\database.py" @'
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy import text
from typing import AsyncGenerator
from .config import settings

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def check_db_connection() -> bool:
    try:
        async with AsyncSessionLocal() as session:
            await session.execute(text("SELECT 1"))
        return True
    except Exception:
        return False
'@

# ── app\auth.py ───────────────────────────────────────────────────────────────
Set-Content "$base\app\auth.py" @'
from datetime import datetime, timedelta, timezone
from uuid import UUID
import bcrypt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from .config import settings
from .database import get_db
from .models.user import User, UserRole

security = HTTPBearer()


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())


def create_access_token(user_id: str, role: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode({"sub": user_id, "role": role, "exp": expire}, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> User:
    payload = decode_token(credentials.credentials)
    result = await db.execute(select(User).where(User.id == UUID(payload["sub"])))
    user = result.scalar_one_or_none()
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="User not found or inactive")
    return user


def require_roles(*roles: UserRole):
    async def check(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(status_code=403, detail=f"Access denied.")
        return user
    return check


require_admin = require_roles(UserRole.ADMIN)
require_govt = require_roles(UserRole.ADMIN, UserRole.GOVERNMENT_AUTHORITY)
require_engineer = require_roles(
    UserRole.ADMIN, UserRole.SURVEY_ENGINEER, UserRole.CAD_OPERATOR, UserRole.LAND_DEVELOPER
)
'@

# ── app\api\auth.py ───────────────────────────────────────────────────────────
Set-Content "$base\app\api\auth.py" @'
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, EmailStr
from ..database import get_db
from ..models.user import User, UserRole
from ..auth import hash_password, verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["Authentication"])


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RegisterRequest(BaseModel):
    email: EmailStr
    full_name: str
    password: str
    role: UserRole = UserRole.CAD_OPERATOR


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    full_name: str


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == body.email))
    user = result.scalar_one_or_none()
    if not user or not verify_password(body.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token(str(user.id), user.role.value)
    return TokenResponse(access_token=token, role=user.role.value, full_name=user.full_name)


@router.post("/register", response_model=TokenResponse)
async def register(body: RegisterRequest, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(User).where(User.email == body.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")
    user = User(
        email=body.email,
        full_name=body.full_name,
        hashed_password=hash_password(body.password),
        role=body.role,
    )
    db.add(user)
    await db.flush()
    token = create_access_token(str(user.id), user.role.value)
    return TokenResponse(access_token=token, role=user.role.value, full_name=user.full_name)
'@

# ── app\api\sites.py ──────────────────────────────────────────────────────────
Set-Content "$base\app\api\sites.py" @'
import os, uuid
from uuid import UUID
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from ..database import get_db
from ..models.site import Site, SiteStatus
from ..models.user import User, UserRole
from ..auth import get_current_user, require_engineer
from ..config import settings

router = APIRouter(prefix="/sites", tags=["Sites"])
ALLOWED_EXT = {".jpg", ".jpeg", ".png", ".pdf", ".tif", ".tiff"}


class SiteCreate(BaseModel):
    name: str
    description: Optional[str] = None
    district: Optional[str] = None
    taluk: Optional[str] = None
    survey_number: Optional[str] = None
    area_sqm: Optional[float] = None


class SiteOut(BaseModel):
    id: UUID
    name: str
    description: Optional[str]
    district: Optional[str]
    taluk: Optional[str]
    survey_number: Optional[str]
    area_sqm: Optional[float]
    sketch_original_filename: Optional[str]
    status: SiteStatus
    model_config = {"from_attributes": True}


@router.get("", response_model=List[SiteOut])
async def list_sites(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    q = select(Site)
    if current_user.role != UserRole.ADMIN:
        q = q.where(Site.created_by_id == current_user.id)
    result = await db.execute(q.order_by(Site.created_at.desc()))
    return result.scalars().all()


@router.get("/{site_id}", response_model=SiteOut)
async def get_site(site_id: UUID, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    result = await db.execute(select(Site).where(Site.id == site_id))
    site = result.scalar_one_or_none()
    if not site:
        raise HTTPException(404, "Site not found")
    return site


@router.post("", response_model=SiteOut)
async def create_site(body: SiteCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(require_engineer)):
    site = Site(**body.model_dump(), created_by_id=current_user.id)
    db.add(site)
    await db.flush()
    return site


@router.post("/{site_id}/upload-sketch", response_model=SiteOut)
async def upload_sketch(site_id: UUID, file: UploadFile = File(...), db: AsyncSession = Depends(get_db), current_user: User = Depends(require_engineer)):
    result = await db.execute(select(Site).where(Site.id == site_id))
    site = result.scalar_one_or_none()
    if not site:
        raise HTTPException(404, "Site not found")
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_EXT:
        raise HTTPException(400, f"File type not allowed.")
    content = await file.read()
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    save_path = os.path.join(settings.UPLOAD_DIR, f"{site_id}_{uuid.uuid4().hex}{ext}")
    with open(save_path, "wb") as f:
        f.write(content)
    site.sketch_file_path = save_path
    site.sketch_original_filename = file.filename
    site.status = SiteStatus.PENDING
    await db.flush()
    return site
'@

# ── app\api\pipeline_types.py ─────────────────────────────────────────────────
Set-Content "$base\app\api\pipeline_types.py" @'
from uuid import UUID
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from ..database import get_db
from ..models.pipeline import PipelineType
from ..auth import require_govt, get_current_user

router = APIRouter(prefix="/pipeline-types", tags=["Pipeline Types"])


class PipelineTypeCreate(BaseModel):
    name: str
    code: str
    description: Optional[str] = None
    cad_layer_name: str
    cad_color_index: Optional[str] = None
    cad_line_type: str = "CONTINUOUS"
    cad_line_weight: float = 0.25
    min_buffer_zone_m: float = 0.0
    is_public: bool = True


class PipelineTypeOut(BaseModel):
    id: UUID
    name: str
    code: str
    description: Optional[str]
    cad_layer_name: str
    cad_color_index: Optional[str]
    cad_line_type: str
    cad_line_weight: float
    min_buffer_zone_m: float
    is_public: bool
    is_active: bool
    model_config = {"from_attributes": True}


@router.get("", response_model=List[PipelineTypeOut])
async def list_pipeline_types(db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    result = await db.execute(select(PipelineType).where(PipelineType.is_active == True))
    return result.scalars().all()


@router.post("", response_model=PipelineTypeOut)
async def create_pipeline_type(body: PipelineTypeCreate, db: AsyncSession = Depends(get_db), _=Depends(require_govt)):
    existing = await db.execute(select(PipelineType).where(PipelineType.code == body.code))
    if existing.scalar_one_or_none():
        raise HTTPException(400, f"Code already exists")
    pt = PipelineType(**body.model_dump())
    db.add(pt)
    await db.flush()
    return pt


@router.delete("/{type_id}")
async def deactivate_pipeline_type(type_id: UUID, db: AsyncSession = Depends(get_db), _=Depends(require_govt)):
    result = await db.execute(select(PipelineType).where(PipelineType.id == type_id))
    pt = result.scalar_one_or_none()
    if not pt:
        raise HTTPException(404, "Not found")
    pt.is_active = False
    return {"message": f"Pipeline type deactivated"}
'@

# ── alembic\env.py ────────────────────────────────────────────────────────────
Set-Content "$base\alembic\env.py" @'
import asyncio, sys, os
from logging.config import fileConfig
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config
from alembic import context

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.models.base import Base
from app.models import *  # noqa
from app.config import settings

config = context.config
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


run_migrations_online()
'@

# ── alembic.ini ───────────────────────────────────────────────────────────────
Set-Content "$base\alembic.ini" @'
[alembic]
script_location = alembic
prepend_sys_path = .
version_path_separator = os

[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatters]
keys = generic

[logger_root]
level = WARN
handlers = console
qualname =

[logger_sqlalchemy]
level = WARN
handlers =
qualname = sqlalchemy.engine

[logger_alembic]
level = INFO
handlers =
qualname = alembic

[handler_console]
class = StreamHandler
args = (sys.stderr,)
level = NOTSET
formatter = generic

[formatter_generic]
format = %(levelname)-5.5s [%(name)s] %(message)s
datefmt = %H:%M:%S
'@

# ── .env ──────────────────────────────────────────────────────────────────────
if (-Not (Test-Path "$base\.env")) {
    Set-Content "$base\.env" @'
DEBUG=false
DATABASE_URL=postgresql+asyncpg://cad_user:password@localhost:5432/cad_automation
SECRET_KEY=change-this-to-a-long-random-string
ACCESS_TOKEN_EXPIRE_MINUTES=480
ANTHROPIC_API_KEY=sk-ant-your-key-here
UPLOAD_DIR=./uploads
OUTPUT_DIR=./outputs
ALLOWED_ORIGINS=["http://localhost:3000","http://localhost:5173"]
'@
    Write-Host ".env created — open it and fill in your values." -ForegroundColor Yellow
} else {
    Write-Host ".env already exists — skipping." -ForegroundColor Cyan
}

# ── seed_admin.py ─────────────────────────────────────────────────────────────
Set-Content "$base\seed_admin.py" @'
import asyncio, sys, os
sys.path.insert(0, os.path.dirname(__file__))

from app.database import AsyncSessionLocal
from app.models.user import User, UserRole
from app.auth import hash_password, create_access_token
from sqlalchemy import select


async def seed():
    email = input("Admin email: ").strip()
    name = input("Admin full name: ").strip()
    password = input("Admin password: ").strip()
    async with AsyncSessionLocal() as db:
        existing = await db.execute(select(User).where(User.email == email))
        if existing.scalar_one_or_none():
            print(f"User {email} already exists.")
            return
        user = User(
            email=email,
            full_name=name,
            hashed_password=hash_password(password),
            role=UserRole.ADMIN,
            is_active=True,
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        token = create_access_token(str(user.id), user.role.value)
        print(f"\nAdmin created: {email}")
        print(f"\nJWT token for /admin login:\n\n{token}\n")


if __name__ == "__main__":
    asyncio.run(seed())
'@

Write-Host ""
Write-Host "All files created successfully!" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "  1. Open D:\day1\.env and fill in your DATABASE_URL and ANTHROPIC_API_KEY"
Write-Host "  2. Activate venv:       .venv\Scripts\activate"
Write-Host "  3. Run migrations:      alembic revision --autogenerate -m 'init'"
Write-Host "                          alembic upgrade head"
Write-Host "  4. Create admin user:   python seed_admin.py"
Write-Host "  5. Start server:        uvicorn app.main:app --reload --port 8000"
Write-Host "  6. Open browser:        http://localhost:8000/docs"