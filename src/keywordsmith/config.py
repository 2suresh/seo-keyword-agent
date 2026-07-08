"""Application configuration loaded from environment / .env."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central settings object. Values come from environment or a .env file."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # HuggingFace Inference API (hosted LLM + embeddings)
    hf_token: str = ""
    llm_model: str = "Qwen/Qwen2.5-7B-Instruct"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    hf_provider: str = "auto"
    llm_temperature: float = 0.3
    llm_max_new_tokens: int = 512

    # Chroma (local persistent store)
    chroma_persist_dir: str = "./data/chroma"
    chroma_collection: str = "keywords"

    # Keyword generation
    min_keywords: int = 7
    max_keywords: int = 12
    seed_keywords: int = 8
    dedupe_threshold: float = 0.92

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    log_level: str = "info"


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()
