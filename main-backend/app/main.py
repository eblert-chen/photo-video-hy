import logging
from contextlib import asynccontextmanager
from pathlib import Path

from arq import create_pool
from arq.connections import RedisSettings
from fastapi import FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .api import auth, chat, task
from .config import settings
from .database import init_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("main-backend")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up: initializing database")
    await init_db()

    redis_settings = RedisSettings.from_dsn(settings.redis_url)
    app.state.arq_pool = await create_pool(redis_settings)
    logger.info("arq pool created")

    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)

    yield

    logger.info("Shutting down")
    await app.state.arq_pool.close()


app = FastAPI(
    title="Huayang API",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(task.router, prefix="/api/tasks", tags=["tasks"])

app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")


@app.get("/api/health")
async def health_check():
    from .database import engine
    from sqlalchemy import text

    db_ok = False
    gpu_ok = False

    try:
        async with engine.begin() as conn:
            await conn.execute(text("SELECT 1"))
        db_ok = True
    except Exception as e:
        logger.error("Database health check failed: %s", e)

    try:
        from .services.gpu_client import GPUClient
        gpu = GPUClient()
        await gpu.health_check()
        gpu_ok = True
    except Exception as e:
        logger.warning("GPU health check failed: %s", e)

    return {
        "status": "ok" if (db_ok and gpu_ok) else "degraded",
        "database": "ok" if db_ok else "error",
        "gpu_server": "ok" if gpu_ok else "unreachable",
    }


@app.post("/api/internal/upload")
async def internal_upload(
    file: UploadFile = File(...),
    task_id: str = Form(...),
):
    logger.info("Received upload for task %s: %s", task_id, file.filename)

    file_path = Path(settings.upload_dir) / file.filename
    content = await file.read()
    file_path.write_bytes(content)
    logger.info("Saved file: %s (%d bytes)", file_path, len(content))

    return {"status": "ok", "filename": file.filename}
