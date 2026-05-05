import asyncio
import os
import sys
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from ..database import AsyncSessionLocal
from ..models.site import Site, SiteStatus
from ..models.job import ProcessingJob, JobStatus
from ..ai.gemini_service import extract_geometry_from_sketch
from ..cad.generator import generate_cad
from ..cad.freecad_service import generate_3d_preview
from .constraint_checker import validate_geometry

async def process_site_task(site_id: UUID, user_id: UUID):
    async with AsyncSessionLocal() as db:
        # Fetch site
        result = await db.execute(select(Site).where(Site.id == site_id))
        site = result.scalar_one_or_none()
        
        if not site or not site.sketch_file_path:
            return

        try:
            # Check for previous clarification answers
            prev_job_res = await db.execute(
                select(ProcessingJob)
                .where(ProcessingJob.site_id == site_id)
                .where(ProcessingJob.clarification_answers != None)
                .order_by(ProcessingJob.created_at.desc())
                .limit(1)
            )
            prev_job = prev_job_res.scalars().first()
            answers = prev_job.clarification_answers if prev_job else None

            # Create Job
            job = ProcessingJob(
                site_id=site_id,
                user_id=user_id,
                status=JobStatus.QUEUED,
                clarification_answers=answers
            )
            db.add(job)
            site.status = SiteStatus.PROCESSING
            await db.commit()
            await db.refresh(job)
            
            # 1. AI Extraction
            job.status = JobStatus.EXTRACTING_GEOMETRY
            job.progress_percent = 20
            await db.commit()
            
            # Since Gemini extraction is blocking, run in threadpool
            geometry = await asyncio.to_thread(
                extract_geometry_from_sketch, 
                site.sketch_file_path,
                answers
            )
            
            job.extracted_geometry = geometry
            site.extracted_geometry = geometry
            job.progress_percent = 40
            await db.commit()
            
            # 2. Applying Constraints (Dynamic Regulation Loader)
            job.status = JobStatus.APPLYING_CONSTRAINTS
            job.progress_percent = 60
            await db.commit()
            
            violations, clarifications = await validate_geometry(
                db, 
                geometry, 
                district=site.district, 
                taluk=site.taluk,
                land_usage_code=site.land_usage_code
            )
            # Filter out questions that have already been answered to prevent loops
            if clarifications and answers:
                filtered_clarifications = []
                for q in clarifications:
                    # Simple heuristic: if any previous question is a 80% match or 
                    # if the user already answered a 'scale' or 'utility' question, skip it.
                    q_lower = q.lower()
                    if any(prev_q.lower()[:20] in q_lower for prev_q in answers.keys()):
                        continue
                    filtered_clarifications.append(q)
                clarifications = filtered_clarifications

            job.constraint_violations = violations
            job.clarification_questions = clarifications
            
            # AUTO-PILOT: Flag critical violations but ALWAYS generate CAD files.
            # The PDF report will prominently display all violations.
            has_critical = any(v.get("severity") == "critical" for v in violations)
            has_violations = bool(violations)
            
            # 3. CAD Generation & Reporting (always runs)
            job.status = JobStatus.GENERATING_CAD
            job.progress_percent = 80
            await db.commit()
            
            site_info = {
                "name": site.name,
                "district": site.district,
                "taluk": site.taluk,
                "survey_number": site.survey_number,
                "status": "⚠️ REVIEW REQUIRED — Regulatory Violations Detected" if has_violations else "Compliant"
            }
            
            # Use separate script for FreeCAD to avoid thread-safety issues
            import subprocess
            import json
            try:
                # Get path to worker_3d.py relative to this file
                worker_path = os.path.join(os.path.dirname(__file__), "..", "cad", "worker_3d.py")
                cmd = [
                    sys.executable, 
                    worker_path, 
                    str(site_id), 
                    json.dumps(geometry)
                ]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                if result.returncode == 0:
                    step_path = result.stdout.strip().split("\n")[-1] # Get last line as path
                else:
                    job.error_message = f"3D Error: {result.stderr}"
                    step_path = ""
            except Exception as e:
                job.error_message = f"Subprocess Launch Error: {str(e)}"
                step_path = ""
            
            # Parallelize CAD (DXF/PDF)
            dxf_path, dwg_path, pdf_path = await asyncio.to_thread(
                generate_cad, 
                str(site_id), 
                geometry, 
                site_info, 
                job.constraint_violations
            )
            
            job.output_dxf_path = dxf_path
            job.output_dwg_path = dwg_path
            job.output_pdf_path = pdf_path
            job.output_step_path = step_path if step_path and not step_path.startswith("ERROR") else ""
            
            # 4. Mark as completed — flag violations if present
            job.status = JobStatus.COMPLETED
            job.progress_percent = 100
            # Site stays NEEDS_CLARIFICATION if violations exist so user knows to review
            # but files are fully generated and downloadable
            site.status = SiteStatus.NEEDS_CLARIFICATION if has_violations else SiteStatus.COMPLETED
            await db.commit()
            
        except Exception as e:
            if 'job' in locals() and job:
                job.status = JobStatus.FAILED
                job.error_message = str(e)
            if 'site' in locals() and site:
                site.status = SiteStatus.FAILED
            await db.commit()
