from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    host: str = "0.0.0.0"
    port: int = 5090
    api_key: str

    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:14b"

    flux_model_path: str = "./models/flux"
    wan_model_path: str = "./models/wan2.1"

    max_image_resolution: int = 1024
    max_video_frames: int = 81
    video_fps: int = 16

    upload_endpoint: str = "http://localhost:8001/api/internal/upload"
    memory_flush_threshold: float = 0.9

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
