from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration sourced from environment variables."""

    musicgen_model_name: str = "facebook/musicgen-large"
    musicgen_device: str | None = None  # "cuda", "mps", or "cpu"; auto-detect when None
    max_generation_seconds: int = 15
    base_generation_seconds: int = 12
    sample_rate: int = 32000
    enable_melody_conditioning: bool = True
    log_level: str = "INFO"
    data_dir: str = "storage"
    database_url: str = "sqlite:///storage/beatmaker.db"
    loop_repetitions: int = 2

    class Config:
        env_prefix = "BEATMAKER_"
        env_file = ".env"
        case_sensitive = False


@lru_cache
def get_settings() -> Settings:
    return Settings()
