from uuid import UUID
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from pydantic import BaseModel

from ..database import get_db
from ..models.regulation import Regulation, RegulationCategory, RegulationScope
from ..auth import require_govt, require_engineer, get_current_user

router = APIRouter(prefix="/regulations", tags=["Regulations"])


# ── Schemas ──────────────────────────────────────────────────────────────────

class CategoryCreate(BaseModel):
    name: str
    description: Optional[str] = None
    icon: Optional[str] = None


class CategoryOut(BaseModel):
    id: UUID
    name: str
    description: Optional[str]
    icon: Optional[str]
    is_active: bool
    model_config = {"from_attributes": True}


class RegulationCreate(BaseModel):
    code: str
    title: str
    description: str
    scope: RegulationScope = RegulationScope.STATE
    applicable_districts: Optional[List[str]] = None
    applicable_taluks: Optional[List[str]] = None
    constraint_parameters: dict = {}
    conflicts_with: List[str] = []
    authority: Optional[str] = None
    reference_document: Optional[str] = None
    effective_date: Optional[str] = None
    category_id: Optional[UUID] = None


class RegulationUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    constraint_parameters: Optional[dict] = None
    conflicts_with: Optional[List[str]] = None
    applicable_districts: Optional[List[str]] = None
    applicable_taluks: Optional[List[str]] = None
    authority: Optional[str] = None
    reference_document: Optional[str] = None
    is_active: Optional[bool] = None


class RegulationOut(BaseModel):
    id: UUID
    code: str
    title: str
    description: str
    scope: str
    applicable_districts: Optional[List[str]]
    applicable_taluks: Optional[List[str]]
    constraint_parameters: dict
    conflicts_with: List[str]
    authority: Optional[str]
    reference_document: Optional[str]
    effective_date: Optional[str]
    is_active: bool
    category_id: Optional[UUID]
    model_config = {"from_attributes": True}


# ── Category endpoints ────────────────────────────────────────────────────────

@router.get("/categories", response_model=List[CategoryOut])
async def list_categories(db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    result = await db.execute(select(RegulationCategory).where(RegulationCategory.is_active == True))
    return result.scalars().all()


@router.post("/categories", response_model=CategoryOut)
async def create_category(body: CategoryCreate, db: AsyncSession = Depends(get_db), _=Depends(require_govt)):
    cat = RegulationCategory(**body.model_dump())
    db.add(cat)
    await db.flush()
    return cat


# ── Regulation endpoints ──────────────────────────────────────────────────────

@router.get("", response_model=List[RegulationOut])
async def list_regulations(
    district: Optional[str] = Query(None),
    taluk: Optional[str] = Query(None),
    category_id: Optional[UUID] = Query(None),
    active_only: bool = Query(True),
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_user),
):
    """
    Dynamically fetch regulations filtered by district/taluk.
    Returns regulations that are either statewide (null applicable_districts)
    or explicitly include the requested district.
    """
    q = select(Regulation)
    if active_only:
        q = q.where(Regulation.is_active == True)
    if category_id:
        q = q.where(Regulation.category_id == category_id)

    result = await db.execute(q)
    regs = result.scalars().all()

    # Filter by district/taluk in Python (JSON field filtering)
    if district:
        regs = [
            r for r in regs
            if r.applicable_districts is None or district in (r.applicable_districts or [])
        ]
    if taluk:
        regs = [
            r for r in regs
            if r.applicable_taluks is None or taluk in (r.applicable_taluks or [])
        ]

    return regs


@router.get("/{regulation_id}", response_model=RegulationOut)
async def get_regulation(regulation_id: UUID, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    result = await db.execute(select(Regulation).where(Regulation.id == regulation_id))
    reg = result.scalar_one_or_none()
    if not reg:
        raise HTTPException(404, "Regulation not found")
    return reg


@router.post("", response_model=RegulationOut)
async def create_regulation(body: RegulationCreate, db: AsyncSession = Depends(get_db), _=Depends(require_govt)):
    existing = await db.execute(select(Regulation).where(Regulation.code == body.code))
    if existing.scalar_one_or_none():
        raise HTTPException(400, f"Regulation code '{body.code}' already exists")
    reg = Regulation(**body.model_dump())
    db.add(reg)
    await db.flush()
    return reg


@router.patch("/{regulation_id}", response_model=RegulationOut)
async def update_regulation(
    regulation_id: UUID, body: RegulationUpdate,
    db: AsyncSession = Depends(get_db), _=Depends(require_govt)
):
    result = await db.execute(select(Regulation).where(Regulation.id == regulation_id))
    reg = result.scalar_one_or_none()
    if not reg:
        raise HTTPException(404, "Regulation not found")
    for field, value in body.model_dump(exclude_none=True).items():
        setattr(reg, field, value)
    await db.flush()
    return reg


@router.delete("/{regulation_id}")
async def deactivate_regulation(regulation_id: UUID, db: AsyncSession = Depends(get_db), _=Depends(require_govt)):
    """Soft delete — sets is_active=False. Regulations are never hard-deleted."""
    result = await db.execute(select(Regulation).where(Regulation.id == regulation_id))
    reg = result.scalar_one_or_none()
    if not reg:
        raise HTTPException(404, "Regulation not found")
    reg.is_active = False
    return {"message": f"Regulation '{reg.code}' deactivated"}
