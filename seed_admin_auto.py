import asyncio, sys, os
sys.path.insert(0, os.path.dirname(__file__))

from app.database import AsyncSessionLocal
from app.models.user import User, UserRole
from app.auth import hash_password, create_access_token
from sqlalchemy import select

async def seed():
    email = "admin@cad.com"
    name = "System Admin"
    password = "admin"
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
        print(f"JWT token for /admin login:\n{token}\n")

if __name__ == "__main__":
    asyncio.run(seed())
