import asyncio
import logging
from typing import Optional

import httpx

from ..config import settings

logger = logging.getLogger(__name__)


class GPUClient:
    def __init__(self):
        self.base_url = settings.gpu_server_url
        self.api_key = settings.api_key

    def _headers(self) -> dict:
        return {"X-API-Key": self.api_key}

    async def health_check(self) -> dict:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{self.base_url}/health",
                headers=self._headers(),
            )
            resp.raise_for_status()
            return resp.json()

    async def generate_image(self, params: dict) -> dict:
        return await self._retry_request(
            "POST",
            "/inference/image",
            data=params,
            timeout=300,
        )

    async def generate_video(self, params: dict) -> dict:
        return await self._retry_request(
            "POST",
            "/inference/video",
            data=params,
            timeout=900,
        )

    async def _retry_request(
        self,
        method: str,
        path: str,
        data: Optional[dict] = None,
        timeout: int = 120,
        max_retries: int = 3,
    ) -> dict:
        last_error = None
        for attempt in range(max_retries):
            try:
                async with httpx.AsyncClient(timeout=float(timeout)) as client:
                    resp = await client.request(
                        method,
                        f"{self.base_url}{path}",
                        headers=self._headers(),
                        data=data,
                    )
                    if resp.status_code == 503 and attempt < max_retries - 1:
                        wait = 2**attempt
                        logger.warning("GPU busy, retrying in %ds (attempt %d)", wait, attempt + 1)
                        await asyncio.sleep(wait)
                        continue
                    resp.raise_for_status()
                    return resp.json()
            except (httpx.HTTPError, httpx.TimeoutException) as e:
                last_error = e
                if attempt < max_retries - 1:
                    wait = 2**attempt
                    logger.warning("GPU request failed, retrying in %ds: %s", wait, e)
                    await asyncio.sleep(wait)
        raise RuntimeError(f"GPU request failed after {max_retries} attempts: {last_error}")
