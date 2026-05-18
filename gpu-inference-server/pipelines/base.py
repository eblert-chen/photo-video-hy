import logging
from abc import ABC, abstractmethod
from typing import Any

logger = logging.getLogger(__name__)


class BasePipeline(ABC):
    name: str

    @abstractmethod
    async def load(self) -> None:
        """Load model weights into VRAM."""

    @abstractmethod
    async def unload(self) -> None:
        """Remove model from VRAM and free all resources."""

    @abstractmethod
    async def __call__(self, **kwargs) -> Any:
        """Run inference with pipeline-specific parameters."""

    async def __aenter__(self):
        await self.load()
        return self

    async def __aexit__(self, *args):
        await self.unload()
