from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=PROJECT_ROOT / ".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "AU Compass"
    environment: str = "local"
    database_url: str = f"sqlite:///{(PROJECT_ROOT / 'data' / 'au_compass.db').as_posix()}"
    admin_api_token: str = ""
    cors_origins: str = "http://127.0.0.1:8000,http://localhost:8000"
    allowed_hosts: str = ""
    crawl_user_agent: str = "AUCompassPrototype/1.0 (authorised-scope-only)"
    crawl_timeout_seconds: float = 12.0
    crawl_max_pages: int = 5000
    crawl_max_bytes: int = 16_000_000
    crawl_delay_seconds: float = 1.0
    crawl_scheduler_enabled: bool = True
    max_request_chars: int = 3000
    max_upload_bytes: int = 8_000_000
    rate_limit_per_minute: int = 60
    demo_seed_enabled: bool = True
    embedding_provider: str = "hashing"
    embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    llm_provider: str = "extractive"
    bedrock_model_id: str = ""
    aws_region: str = "ap-south-1"

    @property
    def cors_origin_list(self) -> list[str]:
        return [x.strip() for x in self.cors_origins.split(",") if x.strip()]

    @property
    def host_allowlist(self) -> list[str]:
        return [x.strip() for x in self.allowed_hosts.split(",") if x.strip()]

@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
