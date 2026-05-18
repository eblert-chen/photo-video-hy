import logging
from typing import Optional

import torch
from PIL import Image

from .base import BasePipeline
from ..utils.memory import flush_memory, log_memory_state

logger = logging.getLogger(__name__)


class FluxPipeline(BasePipeline):
    name = "flux_txt2img"

    def __init__(self, model_path: str, device: str = "cuda"):
        self.model_path = model_path
        self.device = device
        self.pipe = None

    async def load(self) -> None:
        from diffusers import FluxPipeline as DiffusersFluxPipeline

        logger.info("Loading FLUX pipeline from %s", self.model_path)
        log_memory_state("flux_load_start")

        self.pipe = DiffusersFluxPipeline.from_pretrained(
            self.model_path,
            torch_dtype=torch.bfloat16,
        ).to(self.device)

        self.pipe.enable_model_cpu_offload()

        try:
            from sfast.compilers.stable_diffusion_pipeline_compiler import (
                CompilationConfig,
                compile,
            )
            config = CompilationConfig.Default()
            config.enable_xformers = True
            config.enable_cuda_graph = True
            self.pipe = compile(self.pipe, config)
            logger.info("stable-fast compiled for FLUX")
        except ImportError:
            logger.warning("stable-fast not available, using default pipeline")
            if hasattr(self.pipe, "enable_xformers_memory_efficient_attention"):
                self.pipe.enable_xformers_memory_efficient_attention()

        if hasattr(self.pipe.vae, "enable_tiling"):
            self.pipe.vae.enable_tiling()

        log_memory_state("flux_load_end")

    async def unload(self) -> None:
        logger.info("Unloading FLUX pipeline")
        self.pipe = None
        flush_memory(aggressive=True)
        log_memory_state("flux_unload")

    async def __call__(
        self,
        prompt: str,
        negative_prompt: str = "",
        width: int = 1024,
        height: int = 1024,
        num_inference_steps: int = 30,
        seed: Optional[int] = None,
        guidance_scale: float = 7.5,
    ) -> Image.Image:
        if self.pipe is None:
            raise RuntimeError("Pipeline not loaded. Call load() first.")

        generator = None
        if seed is not None:
            generator = torch.Generator(device=self.device).manual_seed(seed)

        logger.info("Running FLUX inference: %dx%d, %d steps", width, height, num_inference_steps)
        result = self.pipe(
            prompt=prompt,
            negative_prompt=negative_prompt,
            width=width,
            height=height,
            num_inference_steps=num_inference_steps,
            generator=generator,
            guidance_scale=guidance_scale,
        )
        return result.images[0]
