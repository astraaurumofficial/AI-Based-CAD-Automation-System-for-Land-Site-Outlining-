import asyncio
from app.database import AsyncSessionLocal
from app.models.site import Site
from sqlalchemy import select

async def get_latest_geometry():
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Site).order_by(Site.created_at.desc()).limit(1))
        site = result.scalar_one_or_none()
        if site:
            print(f"Site Name: {site.name}")
            print(f"Extracted Geometry:\n{site.extracted_geometry}")
        else:
            print("No sites found.")

if __name__ == "__main__":
    asyncio.run(get_latest_geometry())
