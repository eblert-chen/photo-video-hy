from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/huayang"
    redis_url: str = "redis://localhost:6379/0"
    secret_key: str = "change-me-in-production-use-openssl-rand-hex-32"
    access_token_expire_minutes: int = 60

    api_key: str = "shared-secret-for-gpu-server"
    gpu_server_url: str = "http://localhost:5090"

    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:14b"

    upload_dir: str = "./uploads"
    max_upload_size_mb: int = 500

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
