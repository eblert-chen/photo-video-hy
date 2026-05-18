import json
from typing import AsyncGenerator, Optional

import httpx

from ..config import settings


class LLMService:
    def __init__(self):
        self.base_url = settings.ollama_base_url
        self.model = settings.ollama_model

    async def chat_stream(
        self,
        messages: list[dict],
        system_prompt: Optional[str] = None,
    ) -> AsyncGenerator[str, None]:
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": True,
        }
        if system_prompt:
            payload["messages"].insert(0, {"role": "system", "content": system_prompt})

        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream("POST", f"{self.base_url}/api/chat", json=payload) as resp:
                async for line in resp.aiter_lines():
                    if not line.strip():
                        continue
                    try:
                        chunk = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    token = chunk.get("message", {}).get("content", "")
                    if token:
                        yield token

    async def chat_sync(self, messages: list[dict], system_prompt: Optional[str] = None) -> str:
        result = []
        async for token in self.chat_stream(messages, system_prompt):
            result.append(token)
        return "".join(result)
