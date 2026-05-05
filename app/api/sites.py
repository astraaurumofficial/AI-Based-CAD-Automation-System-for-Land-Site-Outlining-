import os, uuid
from datetime import datetime
from uuid import UUID
from typing import Optional, List, Any, Dict
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from pydantic import BaseModel
from ..database import get_db
from ..models.site import Site, SiteStatus
from ..models.user import User, UserRole
from ..auth import get_current_user, require_engineer
from ..config import settings
from ..services.job_worker import process_site_task

router = APIRouter(prefix="/sites", tags=["Sites"])
ALLOWED_EXT = {".jpg", ".jpeg", ".png", ".pdf", ".tif", ".tiff"}


class SiteCreate(BaseModel):
    name: str
    description: Optional[str] = None
    district: Optional[str] = None
    taluk: Optional[str] = None
    survey_number: Optional[str] = None
    area_sqm: Optional[float] = None
    land_usage_code: Optional[str] = None


class SiteOut(BaseModel):
    id: UUID
    name: str
    description: Optional[str]
    district: Optional[str]
    taluk: Optional[str]
    survey_number: Optional[str]
    area_sqm: Optional[float]
    land_usage_code: Optional[str]
    sketch_original_filename: Optional[str]
    sketch_file_path: Optional[str] = None
    status: SiteStatus
    model_config = {"from_attributes": True}


class JobOut(BaseModel):
    id: UUID
    status: str
    error_message: Optional[str]
    output_pdf_path: Optional[str]
    output_dxf_path: Optional[str]
    output_step_path: Optional[str]
    progress_percent: Optional[int]
    constraint_violations: Optional[Any]
    clarification_questions: Optional[Any]
    created_at: datetime
    model_config = {"from_attributes": True}


class SiteDetailOut(SiteOut):
    jobs: List[JobOut] = []


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str



@router.get("", response_model=List[SiteOut])
async def list_sites(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    q = select(Site)
    if current_user.role != UserRole.ADMIN:
        q = q.where(Site.created_by_id == current_user.id)
    result = await db.execute(q.order_by(Site.created_at.desc()))
    return result.scalars().all()


@router.get("/{site_id}", response_model=SiteDetailOut)
async def get_site(site_id: UUID, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):

    result = await db.execute(
        select(Site)
        .options(selectinload(Site.jobs))
        .where(Site.id == site_id)
    )
    site = result.scalar_one_or_none()
    if not site:
        raise HTTPException(404, "Site not found")
    return site


@router.post("", response_model=SiteOut)
async def create_site(body: SiteCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(require_engineer)):
    try:
        site = Site(**body.model_dump(), created_by_id=current_user.id)
        db.add(site)
        await db.flush()
        await db.refresh(site)
        return site
    except Exception as e:
        print(f"DEBUG: Error creating site: {e}")
        raise HTTPException(status_code=500, detail=str(e))


class ClarificationSubmit(BaseModel):
    answers: Dict[str, str]


@router.post("/{site_id}/clarify", response_model=SiteOut)
async def submit_clarification(
    site_id: UUID, 
    body: ClarificationSubmit,
    background_tasks: BackgroundTasks, 
    db: AsyncSession = Depends(get_db), 
    current_user: User = Depends(require_engineer)
):
    result = await db.execute(
        select(Site)
        .options(selectinload(Site.jobs))
        .where(Site.id == site_id)
    )
    site = result.scalar_one_or_none()
    if not site:
        raise HTTPException(404, "Site not found")
        
    if site.jobs:
        latest_job = sorted(site.jobs, key=lambda j: j.created_at, reverse=True)[0]
        latest_job.clarification_answers = body.answers
        
    site.status = SiteStatus.PENDING
    await db.commit()
    
    background_tasks.add_task(process_site_task, site.id, current_user.id)
    return site


@router.post("/{site_id}/upload-sketch", response_model=SiteOut)
async def upload_sketch(site_id: UUID, background_tasks: BackgroundTasks, file: UploadFile = File(...), db: AsyncSession = Depends(get_db), current_user: User = Depends(require_engineer)):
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
    await db.commit()
    await db.refresh(site)
    
    background_tasks.add_task(process_site_task, site.id, current_user.id)
    
    return site


@router.post("/{site_id}/reprocess", response_model=SiteOut)
async def reprocess_site(
    site_id: UUID, 
    background_tasks: BackgroundTasks, 
    db: AsyncSession = Depends(get_db), 
    current_user: User = Depends(require_engineer)
):
    result = await db.execute(select(Site).where(Site.id == site_id))
    site = result.scalar_one_or_none()
    if not site:
        raise HTTPException(404, "Site not found")
    if not site.sketch_file_path:
        raise HTTPException(400, "No sketch file found to process.")
        
    site.status = SiteStatus.PENDING
    await db.commit()
    await db.refresh(site)
    
    background_tasks.add_task(process_site_task, site.id, current_user.id)
    return site


@router.post("/{site_id}/chat", response_model=ChatResponse)
async def chat_with_assistant(
    site_id: UUID,
    body: ChatRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    from ..ai.gemini_service import get_chat_response
    
    result = await db.execute(
        select(Site)
        .options(selectinload(Site.jobs))
        .where(Site.id == site_id)
    )
    site = result.scalar_one_or_none()
    if not site:
        raise HTTPException(404, "Site not found")
        
    latest_job = None
    if site.jobs:
        latest_job = sorted(site.jobs, key=lambda j: j.created_at, reverse=True)[0]
    
    # Prepare context
    context = {
        "site_name": site.name,
        "district": site.district,
        "taluk": site.taluk,
        "geometry": site.extracted_geometry,
        "violations": latest_job.constraint_violations if latest_job else [],
        "status": site.status
    }
    
    # Get history
    history = latest_job.conversation_history if latest_job else []
    
    try:
        ai_msg = await get_chat_response(body.message, context, history)
        
        # Update history
        if latest_job:
            new_history = list(history) # Create a fresh copy
            new_history.append({"role": "user", "content": body.message})
            new_history.append({"role": "assistant", "content": ai_msg})
            latest_job.conversation_history = new_history
            await db.commit()
            
        return ChatResponse(response=ai_msg)
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print(f"DEBUG: Chat Error Traceback: {error_detail}")
        return ChatResponse(response=f"AI Engine Error: {str(e)}")
