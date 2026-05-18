import logging
from datetime import datetime, timezone

from arq import cron
from arq.connections import RedisSettings
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from .config import settings
from .database import async_session_maker
from .services.gpu_client import GPUClient
from .services.task_service import (
    complete_task,
    fail_task,
    set_task_running,
    update_task_progress,
)

logger = logging.getLogger(__name__)


async def generate_image_job(ctx, task_id: str, params: dict) -> None:
    session_factory: async_sessionmaker = ctx["session_factory"]
    gpu: GPUClient = ctx["gpu_client"]
    db: AsyncSession = session_factory()

    try:
        await set_task_running(db, str(task_id))
        await update_task_progress(db, str(task_id), 0.05)

        await gpu.health_check()
        await update_task_progress(db, str(task_id), 0.10)

        result = await gpu.generate_image(params)
        await update_task_progress(db, str(task_id), 0.90)

        await complete_task(db, str(task_id), result.get("filename", ""))
        logger.info("Image job %s completed", task_id)
    except Exception as e:
        logger.exception("Image job %s failed", task_id)
        await fail_task(db, str(task_id), str(e))
    finally:
        await db.close()


async def generate_video_job(ctx, task_id: str, params: dict) -> None:
    session_factory: async_sessionmaker = ctx["session_factory"]
    gpu: GPUClient = ctx["gpu_client"]
    db: AsyncSession = session_factory()

    try:
        await set_task_running(db, str(task_id))
        await update_task_progress(db, str(task_id), 0.05)

        await gpu.health_check()
        await update_task_progress(db, str(task_id), 0.10)

        result = await gpu.generate_video(params)
        await update_task_progress(db, str(task_id), 0.90)

        await complete_task(db, str(task_id), result.get("filename", ""))
        logger.info("Video job %s completed", task_id)
    except Exception as e:
        logger.exception("Video job %s failed", task_id)
        await fail_task(db, str(task_id), str(e))
    finally:
        await db.close()


async def startup(ctx):
    ctx["session_factory"] = async_session_maker
    ctx["gpu_client"] = GPUClient()


async def shutdown(ctx):
    logger.info("Worker shutting down")
