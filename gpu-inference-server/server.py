import asyncio
import logging
import uuid
from pathlib import Path
from typing import Optional

import aiohttp
from fastapi import FastAPI, File, Form, Header, HTTPException, UploadFile
from PIL import Image

from config import settings
from pipelines import FluxPipeline, WanPipeline
from utils.memory import get_gpu_memory_usage, log_memory_state

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("gpu.server")

app = FastAPI(title="Huayang GPU Inference", version="0.1.0")

inference_lock = asyncio.Lock()
loaded_pipeline: Optional[FluxPipeline | WanPipeline] = None

UPLOAD_DIR = Path("./generated")
UPLOAD_DIR.mkdir(exist_ok=True)


async def verify_api_key(x_api_key: str = Header(alias="X-API-Key")) -> str:
    if x_api_key != settings.api_key:
        raise HTTPException(status_code=403, detail="Invalid API key")
    return x_api_key


async def ensure_pipeline(target_cls):
    global loaded_pipeline
    if loaded_pipeline is None or not isinstance(loaded_pipeline, target_cls):
        if loaded_pipeline is not None:
            await loaded_pipeline.unload()
        pipeline = target_cls(
            model_path=(
                settings.flux_model_path
                if target_cls is FluxPipeline
                else settings.wan_model_path
            )
        )
        await pipeline.load()
        loaded_pipeline = pipeline
    return loaded_pipeline


async def upload_result(filename: str, file_bytes: bytes, task_id: str) -> None:
    if not settings.upload_endpoint:
        logger.warning("No upload endpoint configured, saving locally: %s", filename)
        (UPLOAD_DIR / filename).write_bytes(file_bytes)
        return

    async with aiohttp.ClientSession() as session:
        data = aiohttp.FormData()
        data.add_field("file", file_bytes, filename=filename, content_type="application/octet-stream")
        data.add_field("task_id", task_id)
        headers = {"X-API-Key": settings.api_key}
        async with session.post(settings.upload_endpoint, data=data, headers=headers) as resp:
            if resp.status != 200:
                body = await resp.text()
                raise RuntimeError(f"Upload failed ({resp.status}): {body}")


@app.get("/health")
async def health_check(_: str = Header(alias="X-API-Key")):
    return {
        "status": "ok",
        "gpu_memory": get_gpu_memory_usage(),
        "loaded_pipeline": loaded_pipeline.name if loaded_pipeline else None,
    }


@app.get("/models")
async def list_models(_=Header(alias="X-API-Key")):
    return {
        "models": [
            {
                "name": "flux_txt2img",
                "status": "loaded" if isinstance(loaded_pipeline, FluxPipeline) else "not_loaded",
            },
            {
                "name": "wan_t2v",
                "status": "loaded" if isinstance(loaded_pipeline, WanPipeline) else "not_loaded",
            },
        ]
    }


@app.post("/inference/image")
async def generate_image(
    prompt: str = Form(...),
    negative_prompt: str = Form(""),
    width: int = Form(1024),
    height: int = Form(1024),
    num_inference_steps: int = Form(30),
    seed: Optional[int] = Form(None),
    guidance_scale: float = Form(7.5),
    _: str = Header(alias="X-API-Key"),
):
    task_id = str(uuid.uuid4())
    logger.info("Image task %s: prompt=%s", task_id, prompt[:80])

    async with inference_lock:
        try:
            log_memory_state(f"image_start_{task_id}")
            pipeline = await ensure_pipeline(FluxPipeline)
            image = await pipeline(
                prompt=prompt,
                negative_prompt=negative_prompt,
                width=width,
                height=height,
                num_inference_steps=num_inference_steps,
                seed=seed,
                guidance_scale=guidance_scale,
            )
            log_memory_state(f"image_end_{task_id}")
        except Exception as e:
            logger.exception("Image inference failed: %s", task_id)
            raise HTTPException(status_code=500, detail=str(e))

    filename = f"{task_id}.png"
    img_bytes = None

    import io
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    img_bytes = buf.getvalue()

    await upload_result(filename, img_bytes, task_id)

    return {
        "task_id": task_id,
        "status": "completed",
        "filename": filename,
    }


@app.post("/inference/video")
async def generate_video(
    prompt: str = Form(...),
    negative_prompt: str = Form(""),
    num_frames: int = Form(81),
    fps: int = Form(16),
    num_inference_steps: int = Form(50),
    seed: Optional[int] = Form(None),
    guidance_scale: float = Form(7.5),
    _: str = Header(alias="X-API-Key"),
):
    task_id = str(uuid.uuid4())
    logger.info("Video task %s: prompt=%s", task_id, prompt[:80])

    async with inference_lock:
        try:
            log_memory_state(f"video_start_{task_id}")
            pipeline = await ensure_pipeline(WanPipeline)
            frames = await pipeline(
                prompt=prompt,
                negative_prompt=negative_prompt,
                num_frames=num_frames,
                fps=fps,
                num_inference_steps=num_inference_steps,
                seed=seed,
                guidance_scale=guidance_scale,
            )
            log_memory_state(f"video_end_{task_id}")
        except Exception as e:
            logger.exception("Video inference failed: %s", task_id)
            raise HTTPException(status_code=500, detail=str(e))

    filename = f"{task_id}.mp4"
    try:
        mp4_bytes = WanPipeline.frames_to_mp4(frames, fps=fps)
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))

    await upload_result(filename, mp4_bytes, task_id)

    return {
        "task_id": task_id,
        "status": "completed",
        "filename": filename,
    }


@app.on_event("shutdown")
async def shutdown():
    global loaded_pipeline
    if loaded_pipeline is not None:
        logger.info("Shutting down, unloading pipeline: %s", loaded_pipeline.name)
        await loaded_pipeline.unload()
        loaded_pipeline = None
