import uuid
from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


class ImageGenerationRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=4000)
    negative_prompt: str = ""
    width: int = Field(default=1024, ge=256, le=2048)
    height: int = Field(default=1024, ge=256, le=2048)
    num_inference_steps: int = Field(default=30, ge=1, le=100)
    seed: Optional[int] = None
    guidance_scale: float = Field(default=7.5, ge=1.0, le=20.0)


class VideoGenerationRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=4000)
    negative_prompt: str = ""
    num_frames: int = Field(default=81, ge=16, le=81)
    fps: int = Field(default=16, ge=8, le=30)
    num_inference_steps: int = Field(default=50, ge=20, le=100)
    seed: Optional[int] = None
    guidance_scale: float = Field(default=7.5, ge=1.0, le=20.0)


class TaskStatusResponse(BaseModel):
    task_id: uuid.UUID
    task_type: str
    status: str
    progress: float
    result_url: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class TaskListResponse(BaseModel):
    items: list[TaskStatusResponse]
    total: int
    skip: int
    limit: int
