import uuid
from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


class ChatCreate(BaseModel):
    title: Optional[str] = Field(None, max_length=200)


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str
    timestamp: Optional[datetime] = None


class ChatResponse(BaseModel):
    id: uuid.UUID
    title: str
    messages: list[ChatMessage]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ChatListResponse(BaseModel):
    id: uuid.UUID
    title: str
    message_count: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class StreamRequest(BaseModel):
    chat_id: Optional[uuid.UUID] = None
    message: str
