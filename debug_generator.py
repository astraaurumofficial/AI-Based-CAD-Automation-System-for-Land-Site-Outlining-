import asyncio
from app.database import AsyncSessionLocal
from app.models.site import Site
from sqlalchemy import select
from app.cad.generator import generate_cad

async def test_generator():
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Site).order_by(Site.created_at.desc()).limit(1))
        site = result.scalar_one_or_none()
        if site:
            print(f"Testing generation for {site.name}...")
            try:
                geom = site.extracted_geometry
                info = {"name": site.name, "status": "testing"}
                generate_cad(str(site.id), geom, info, [])
                print("Generation SUCCESS!")
            except Exception as e:
                print(f"Generation FAILED: {e}")
                import traceback
                traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_generator())
