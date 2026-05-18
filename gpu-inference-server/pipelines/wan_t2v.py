import logging
import subprocess
import tempfile
from pathlib import Path
from typing import Optional

import torch
from PIL import Image

from .base import BasePipeline
from ..utils.memory import flush_memory, log_memory_state

logger = logging.getLogger(__name__)

VALID_FRAMES = {16, 33, 49, 65, 81}


class WanPipeline(BasePipeline):
    name = "wan_t2v"

    def __init__(self, model_path: str, device: str = "cuda"):
        self.model_path = model_path
        self.device = device
        self.pipe = None

    async def load(self) -> None:
        from diffusers import WanPipeline as DiffusersWanPipeline

        logger.info("Loading Wan2.1 pipeline from %s", self.model_path)
        log_memory_state("wan_load_start")

        self.pipe = DiffusersWanPipeline.from_pretrained(
            self.model_path,
            torch_dtype=torch.bfloat16,
        ).to(self.device)

        self.pipe.enable_model_cpu_offload()

        try:
            self.pipe.unet = torch.compile(
                self.pipe.unet,
                mode="reduce-overhead",
            )
            logger.info("torch.compile applied to Wan2.1 UNet")
        except Exception as e:
            logger.warning("torch.compile failed for Wan2.1: %s", e)

        if hasattr(self.pipe, "enable_vae_slicing"):
            self.pipe.enable_vae_slicing()
        if hasattr(self.pipe, "enable_attention_slicing"):
            self.pipe.enable_attention_slicing()

        log_memory_state("wan_load_end")

    async def unload(self) -> None:
        logger.info("Unloading Wan2.1 pipeline")
        self.pipe = None
        flush_memory(aggressive=True)
        log_memory_state("wan_unload")

    async def __call__(
        self,
        prompt: str,
        negative_prompt: str = "",
        num_frames: int = 81,
        fps: int = 16,
        num_inference_steps: int = 50,
        seed: Optional[int] = None,
        guidance_scale: float = 7.5,
    ) -> list[Image.Image]:
        if self.pipe is None:
            raise RuntimeError("Pipeline not loaded. Call load() first.")

        if num_frames not in VALID_FRAMES:
            raise ValueError(f"num_frames must be one of {VALID_FRAMES}")

        generator = None
        if seed is not None:
            generator = torch.Generator(device=self.device).manual_seed(seed)

        logger.info(
            "Running Wan2.1 inference: %d frames, %d fps, %d steps",
            num_frames, fps, num_inference_steps,
        )
        result = self.pipe(
            prompt=prompt,
            negative_prompt=negative_prompt,
            num_frames=num_frames,
            num_inference_steps=num_inference_steps,
            generator=generator,
            guidance_scale=guidance_scale,
        )
        frames = result.frames[0]
        return [Image.fromarray(frame) for frame in frames]

    @staticmethod
    def frames_to_mp4(frames: list[Image.Image], fps: int = 16) -> bytes:
        with tempfile.TemporaryDirectory() as tmpdir:
            frame_dir = Path(tmpdir) / "frames"
            frame_dir.mkdir()

            for i, frame in enumerate(frames):
                frame.save(frame_dir / f"{i:06d}.png")

            output_path = Path(tmpdir) / "output.mp4"
            cmd = [
                "ffmpeg", "-y",
                "-framerate", str(fps),
                "-i", str(frame_dir / "%06d.png"),
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-crf", "23",
                str(output_path),
            ]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                raise RuntimeError(f"ffmpeg encoding failed: {result.stderr}")

            return output_path.read_bytes()
