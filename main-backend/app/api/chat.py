import json
import uuid
from datetime import datetime, timezone

import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..api.auth import get_current_user
from ..config import settings
from ..database import get_db
from ..models.chat import ChatHistory
from ..models.user import User
from ..schemas.chat import ChatCreate, ChatListResponse, ChatMessage, ChatResponse, StreamRequest

router = APIRouter()


@router.get("/", response_model=list[ChatListResponse])
async def list_chats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(ChatHistory)
        .where(ChatHistory.user_id == current_user.id)
        .order_by(ChatHistory.updated_at.desc())
    )
    chats = result.scalars().all()
    return [
        ChatListResponse(
            id=c.id,
            title=c.title,
            message_count=len(c.messages) if c.messages else 0,
            created_at=c.created_at,
            updated_at=c.updated_at,
        )
        for c in chats
    ]


@router.post("/", response_model=ChatResponse, status_code=status.HTTP_201_CREATED)
async def create_chat(
    data: ChatCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    chat = ChatHistory(
        user_id=current_user.id,
        title=data.title or "New Chat",
        messages=[],
    )
    db.add(chat)
    await db.flush()
    await db.refresh(chat)
    return chat


@router.get("/{chat_id}", response_model=ChatResponse)
async def get_chat(
    chat_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(ChatHistory).where(
            ChatHistory.id == chat_id,
            ChatHistory.user_id == current_user.id,
        )
    )
    chat = result.scalar_one_or_none()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    return chat


@router.delete("/{chat_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chat(
    chat_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(ChatHistory).where(
            ChatHistory.id == chat_id,
            ChatHistory.user_id == current_user.id,
        )
    )
    chat = result.scalar_one_or_none()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    await db.delete(chat)


@router.post("/stream")
async def stream_chat(
    data: StreamRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    chat = None
    if data.chat_id:
        result = await db.execute(
            select(ChatHistory).where(
                ChatHistory.id == data.chat_id,
                ChatHistory.user_id == current_user.id,
            )
        )
        chat = result.scalar_one_or_none()
        if not chat:
            raise HTTPException(status_code=404, detail="Chat not found")

    if chat is None:
        chat = ChatHistory(
            user_id=current_user.id,
            title="New Chat",
            messages=[],
        )
        db.add(chat)
        await db.flush()

    messages = list(chat.messages) if chat.messages else []
    now = datetime.now(timezone.utc).isoformat()
    messages.append({"role": "user", "content": data.message, "timestamp": now})
    chat.messages = messages

    async def event_generator():
        ollama_url = f"{settings.ollama_base_url}/api/chat"
        ollama_payload = {
            "model": settings.ollama_model,
            "messages": [
                {"role": m["role"], "content": m["content"]}
                for m in messages
            ],
            "stream": True,
        }

        full_response = ""
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                async with client.stream("POST", ollama_url, json=ollama_payload) as ollama_resp:
                    async for line in ollama_resp.aiter_lines():
                        if not line.strip():
                            continue
                        try:
                            chunk = json.loads(line)
                        except json.JSONDecodeError:
                            continue
                        token = chunk.get("message", {}).get("content", "")
                        if token:
                            full_response += token
                            yield f"data: {json.dumps({'delta': token, 'done': False})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'delta': '', 'done': True, 'error': str(e)})}\n\n"
            return

        now_done = datetime.now(timezone.utc).isoformat()
        messages.append({"role": "assistant", "content": full_response, "timestamp": now_done})
        chat.messages = messages

        if len(messages) == 2 and chat.title == "New Chat":
            chat.title = data.message[:100] if len(data.message) <= 100 else data.message[:97] + "..."

        yield f"data: {json.dumps({'delta': '', 'done': True, 'chat_id': str(chat.id)})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
