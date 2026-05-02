import asyncio
from uuid import UUID
from app.database import AsyncSessionLocal
from app.models.site import Site, SiteStatus
from app.models.user import User, UserRole
from sqlalchemy import select

async def debug_create_site():
    async with AsyncSessionLocal() as db:
        # Get the admin user
        result = await db.execute(select(User).where(User.email == "admin@cad.com"))
        admin = result.scalar_one_or_none()
        if not admin:
            print("Admin user not found")
            return

        print(f"Found admin: {admin.id}")
        
        try:
            site = Site(
                name="Test Site",
                description="Debug site",
                district="Sample",
                taluk="Sample",
                survey_number="123",
                area_sqm=1000.0,
                created_by_id=admin.id
            )
            db.add(site)
            await db.commit()
            print("Successfully created site via script!")
        except Exception as e:
            print(f"Error creating site: {e}")
            await db.rollback()

if __name__ == "__main__":
    asyncio.run(debug_create_site())
