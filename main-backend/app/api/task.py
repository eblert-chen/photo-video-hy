import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from ..api.auth import get_current_user
from ..config import settings
from ..database import get_db
from ..models.user import User
from ..schemas.task import (
    ImageGenerationRequest,
    TaskListResponse,
    TaskStatusResponse,
    VideoGenerationRequest,
)
from ..services.task_service import (
    create_task,
    delete_task,
    get_task,
    list_tasks,
    task_to_response,
)

router = APIRouter()


@router.post("/image", response_model=TaskStatusResponse, status_code=status.HTTP_201_CREATED)
async def create_image_task(
    data: ImageGenerationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from ..worker import generate_image_job

    task = await create_task(
        db, current_user.id, "image", data.model_dump()
    )

    from arq import ArqRedis
    redis: ArqRedis = router.app.state.arq_pool
    job = await redis.enqueue_job(
        "generate_image_job",
        str(task.id),
        data.model_dump(),
        _max_tries=3,
        _job_timeout=300,
    )
    task.arq_job_id = job.job_id

    return task_to_response(task)


@router.post("/video", response_model=TaskStatusResponse, status_code=status.HTTP_201_CREATED)
async def create_video_task(
    data: VideoGenerationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from ..worker import generate_video_job

    task = await create_task(
        db, current_user.id, "video", data.model_dump()
    )

    from arq import ArqRedis
    redis: ArqRedis = router.app.state.arq_pool
    job = await redis.enqueue_job(
        "generate_video_job",
        str(task.id),
        data.model_dump(),
        _max_tries=3,
        _job_timeout=900,
    )
    task.arq_job_id = job.job_id

    return task_to_response(task)


@router.get("/", response_model=TaskListResponse)
async def list_user_tasks(
    task_type: str | None = Query(None),
    status_filter: str | None = Query(None, alias="status"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    tasks, total = await list_tasks(
        db,
        current_user.id,
        task_type=task_type,
        status=status_filter,
        skip=skip,
        limit=limit,
    )
    return TaskListResponse(
        items=[task_to_response(t) for t in tasks],
        total=total,
        skip=skip,
        limit=limit,
    )


@router.get("/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(
    task_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    task = await get_task(db, task_id, current_user.id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task_to_response(task)


@router.get("/{task_id}/file")
async def download_task_file(
    task_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    task = await get_task(db, task_id, current_user.id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.status != "completed" or not task.result_filename:
        raise HTTPException(status_code=400, detail="File not ready")

    file_path = Path(settings.upload_dir) / task.result_filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found on disk")

    media_type = "video/mp4" if task.task_type == "video" else "image/png"
    return FileResponse(file_path, media_type=media_type)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user_task(
    task_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    deleted = await delete_task(db, task_id, current_user.id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Task not found")
