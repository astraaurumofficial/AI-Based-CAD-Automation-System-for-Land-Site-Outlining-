import asyncio
import uuid
from app.database import AsyncSessionLocal
from app.models.site import Site, SiteStatus
from app.models.user import User
from sqlalchemy import select

async def diagnose():
    async with AsyncSessionLocal() as db:
        try:
            # 1. Check database connection
            print("Checking database connection...")
            await db.execute(select(User).limit(1))
            print("Database connection OK.")

            # 2. Get a user ID (admin or engineer)
            res = await db.execute(select(User).limit(1))
            user = res.scalars().first()
            if not user:
                print("Error: No users found in database.")
                return

            # 3. Try to create a site
            print(f"Attempting to create site for user {user.email}...")
            new_site = Site(
                name="Diagnostic Site",
                district="Test",
                created_by_id=user.id,
                status=SiteStatus.PENDING
            )
            db.add(new_site)
            await db.commit()
            print(f"Success! Site created with ID: {new_site.id}")
            
            # Clean up
            await db.delete(new_site)
            await db.commit()
            print("Diagnostic site cleaned up.")

        except Exception as e:
            print(f"DIAGNOSTIC FAILED: {str(e)}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(diagnose())
