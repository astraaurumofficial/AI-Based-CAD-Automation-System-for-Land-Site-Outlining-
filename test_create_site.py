import httpx
import asyncio

async def test():
    async with httpx.AsyncClient() as client:
        # Login
        resp = await client.post("http://localhost:8000/api/v1/auth/login", json={
            "email": "admin@cad.com",
            "password": "admin"
        })
        print(f"Login status: {resp.status_code}")
        token = resp.json()["access_token"]
        
        # Create site
        resp = await client.post("http://localhost:8000/api/v1/sites", 
            json={
                "name": "Test Site from Script",
                "district": "Test District",
                "taluk": "Test Taluk",
                "description": "Test Description"
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        print(f"Create Site status: {resp.status_code}")
        if resp.status_code != 200:
            print(resp.text)
        else:
            print(resp.json())

if __name__ == "__main__":
    asyncio.run(test())
