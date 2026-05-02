import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from starlette.middleware.sessions import SessionMiddleware

from .config import settings
from .database import engine, check_db_connection
from .models.base import Base
from .admin import setup_admin
from .api import auth, regulations, pipeline_types, sites


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    os.makedirs(settings.OUTPUT_DIR, exist_ok=True)
    db_ok = await check_db_connection()
    if not db_ok:
        raise RuntimeError("Cannot connect to database. Check DATABASE_URL in .env")
    print(f"Database connected.")
    yield
    # Shutdown
    await engine.dispose()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Middleware
app.add_middleware(SessionMiddleware, secret_key=settings.SECRET_KEY)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router,          prefix="/api/v1")
app.include_router(regulations.router,   prefix="/api/v1")
app.include_router(pipeline_types.router, prefix="/api/v1")
app.include_router(sites.router,         prefix="/api/v1")

# Uploads static mount (for uploaded sketch previews)
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

@app.get("/outputs/{filename}")
async def serve_output_file(filename: str):
    """Serve all output files with forced download. Auto-creates .dwg from .dxf if needed."""
    import shutil
    file_path = os.path.join(settings.OUTPUT_DIR, filename)
    
    # If .dwg requested but missing, create it from the .dxf
    if filename.endswith(".dwg") and not os.path.exists(file_path):
        dxf_path = file_path.replace(".dwg", ".dxf")
        if os.path.exists(dxf_path):
            shutil.copy2(dxf_path, file_path)
        else:
            raise HTTPException(status_code=404, detail="Not Found")
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Not Found")
    
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type="application/octet-stream",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

# SQLAdmin panel (sync engine for admin)
from sqlalchemy import create_engine as sync_create_engine
sync_engine = sync_create_engine(
    settings.DATABASE_URL.replace("+asyncpg", "+psycopg2"),
    pool_pre_ping=True,
)
setup_admin(app, sync_engine)


@app.get("/health")
async def health():
    db_ok = await check_db_connection()
    return {
        "status": "ok" if db_ok else "degraded",
        "database": "connected" if db_ok else "disconnected",
        "version": settings.APP_VERSION,
    }


@app.get("/")
async def root():
    return {
        "app": settings.APP_NAME,
        "docs": "/docs",
        "admin": "/admin",
        "health": "/health",
    }
