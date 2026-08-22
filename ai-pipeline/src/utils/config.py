from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    app_name: str = "AI Pipeline"
    debug: bool = False

    database_url: str = "postgresql://search:search@localhost:5432/searchdb"
    redis_url: str = "redis://localhost:6379"

    core_engine_url: str = "http://localhost:50051"
    backend_api_url: str = "http://localhost:8080"
    embedding_model: str = "all-MiniLM-L6-v2"
    embedding_dim: int = 384

    max_chunk_size: int = 512
    chunk_overlap: int = 64
    max_summary_length: int = 200

    storage_path: str = "storage"
    raw_path: str = "storage/raw"
    processed_path: str = "storage/processed"
    seed_dataset_path: str = "data/seed-corpus"

    ai_api_key: str = ""
    ai_provider: str = "gemini"
    ai_base_url: str = ""
    ai_model: str = "gemini-2.0-flash"

    class Config:
        env_file = ".env"


@lru_cache
def get_settings() -> Settings:
    return Settings()
