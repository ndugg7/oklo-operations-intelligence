"""Project-local configuration for Operations Intelligence."""

from __future__ import annotations

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BACKEND_DIR.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Operations Intelligence"
    app_version: str = "1.0.0"
    environment: str = "development"
    db_path: Path = BACKEND_DIR / "data" / "ops_intelligence.db"
    frontend_dist_dir: Path = PROJECT_ROOT / "frontend" / "dist"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:8000"

    # Rate limiting (requests per 60 seconds per client IP)
    rate_limit_per_minute: int = 120
    copilot_rate_limit_per_minute: int = 30

    # Optional server-side Gemini synthesis (strictly disabled by default; no key required)
    enable_gemini_synthesis: bool = False
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-2.0-flash"
    gemini_timeout_seconds: float = 12.0
    gemini_max_requests_per_hour: int = 40

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
