import asyncio
from uuid import UUID
from app.database import AsyncSessionLocal
from app.models.site import Site
from app.models.job import ProcessingJob
from sqlalchemy import select
from app.services.job_worker import process_site_task

async def test_worker():
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Site).order_by(Site.created_at.desc()).limit(1))
        site = result.scalar_one_or_none()
        if site:
            print(f"Testing worker for {site.name} ({site.id})...")
            try:
                await process_site_task(site.id, site.created_by_id)
                print("Worker completed successfully!")
            except Exception as e:
                print(f"Worker FAILED: {e}")
                import traceback
                traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_worker())
