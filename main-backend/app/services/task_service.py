import logging
import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.task import Task
from ..schemas.task import ImageGenerationRequest, TaskStatusResponse, VideoGenerationRequest

logger = logging.getLogger(__name__)


async def create_task(
    db: AsyncSession,
    user_id: uuid.UUID,
    task_type: str,
    parameters: dict,
) -> Task:
    task = Task(
        user_id=user_id,
        task_type=task_type,
        status="queued",
        parameters=parameters,
        progress=0.0,
    )
    db.add(task)
    await db.flush()
    await db.refresh(task)
    return task


async def get_task(
    db: AsyncSession,
    task_id: uuid.UUID,
    user_id: Optional[uuid.UUID] = None,
) -> Optional[Task]:
    stmt = select(Task).where(Task.id == task_id)
    if user_id:
        stmt = stmt.where(Task.user_id == user_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def list_tasks(
    db: AsyncSession,
    user_id: uuid.UUID,
    task_type: Optional[str] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
) -> tuple[list[Task], int]:
    stmt = select(Task).where(Task.user_id == user_id)
    if task_type:
        stmt = stmt.where(Task.task_type == task_type)
    if status:
        stmt = stmt.where(Task.status == status)

    count_stmt = select(Task).where(Task.user_id == user_id)
    if task_type:
        count_stmt = count_stmt.where(Task.task_type == task_type)
    if status:
        count_stmt = count_stmt.where(Task.status == status)

    count_result = await db.execute(count_stmt)
    total = len(count_result.scalars().all())

    stmt = stmt.order_by(Task.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(stmt)
    tasks = result.scalars().all()

    return tasks, total


async def update_task_progress(
    db: AsyncSession,
    task_id: uuid.UUID,
    progress: float,
) -> None:
    task = await get_task(db, task_id)
    if task:
        task.progress = progress


async def set_task_running(db: AsyncSession, task_id: uuid.UUID) -> None:
    task = await get_task(db, task_id)
    if task:
        task.status = "running"


async def complete_task(db: AsyncSession, task_id: uuid.UUID, filename: str) -> None:
    task = await get_task(db, task_id)
    if task:
        task.status = "completed"
        task.result_filename = filename
        task.result_url = f"/uploads/{filename}"
        task.progress = 1.0
        task.completed_at = datetime.now(timezone.utc)


async def fail_task(db: AsyncSession, task_id: uuid.UUID, error: str) -> None:
    task = await get_task(db, task_id)
    if task:
        task.status = "failed"
        task.error_message = error


async def delete_task(db: AsyncSession, task_id: uuid.UUID, user_id: uuid.UUID) -> bool:
    task = await get_task(db, task_id, user_id)
    if not task:
        return False
    await db.delete(task)
    return True


def task_to_response(task: Task) -> TaskStatusResponse:
    return TaskStatusResponse(
        task_id=task.id,
        task_type=task.task_type,
        status=task.status,
        progress=task.progress,
        result_url=task.result_url,
        error_message=task.error_message,
        created_at=task.created_at,
        completed_at=task.completed_at,
    )
