import gc
import logging

import torch

logger = logging.getLogger("gpu.memory")


def get_gpu_memory_usage() -> dict:
    if not torch.cuda.is_available():
        return {"error": "CUDA not available"}

    gpu_info = {}
    for i in range(torch.cuda.device_count()):
        total = torch.cuda.get_device_properties(i).total_mem
        reserved = torch.cuda.memory_reserved(i)
        allocated = torch.cuda.memory_allocated(i)
        free = total - allocated
        gpu_info[i] = {
            "total_gb": round(total / (1024**3), 2),
            "used_gb": round(allocated / (1024**3), 2),
            "free_gb": round(free / (1024**3), 2),
        }
    return gpu_info


def flush_memory(aggressive: bool = False) -> None:
    gc.collect()
    torch.cuda.empty_cache()
    if aggressive:
        torch.cuda.synchronize()
        torch.cuda.reset_peak_memory_stats()


def check_vram_available(required_gb: float, device_id: int = 0) -> bool:
    if not torch.cuda.is_available():
        return False
    total = torch.cuda.get_device_properties(device_id).total_mem
    allocated = torch.cuda.memory_allocated(device_id)
    free = total - allocated
    return (free / (1024**3)) >= required_gb


def log_memory_state(tag: str) -> None:
    info = get_gpu_memory_usage()
    logger.info(f"[{tag}] GPU memory: {info}")
