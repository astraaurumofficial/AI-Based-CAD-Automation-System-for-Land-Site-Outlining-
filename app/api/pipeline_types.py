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
