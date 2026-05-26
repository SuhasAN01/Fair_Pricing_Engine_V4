from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "Shramic Pricing Engine API"
    APP_VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api/v1"
    DEBUG: bool = False

    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/pricing_engine"
    SECRET_KEY: str = "change-me-in-production-use-openssl-rand-hex-32"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

    CORS_ORIGINS: str = "http://localhost:3000,https://*.vercel.app"

    MODEL_PATH: str = ""
    URBAN_MIN_WAGE: float = 250.0

    @property
    def resolved_model_path(self) -> Path:
        """Resolve model path trying multiple strategies."""
        # Strategy 1: explicit env var
        if self.MODEL_PATH:
            p = Path(self.MODEL_PATH)
            if p.exists():
                return p

        # Strategy 2: relative to this config file -> models/wage_model_rf.pkl
        candidates = [
            Path(__file__).resolve().parents[2] / "models" / "wage_model_rf.pkl",
            Path(__file__).resolve().parents[3] / "models" / "wage_model_rf.pkl",
            Path.cwd() / "models" / "wage_model_rf.pkl",
            Path.cwd() / "backend" / "models" / "wage_model_rf.pkl",
            Path("/app/models/wage_model_rf.pkl"),  # Docker
        ]
        for candidate in candidates:
            if candidate.exists():
                return candidate

        # Return the most-likely path even if missing (load() handles absence)
        return Path(__file__).resolve().parents[2] / "models" / "wage_model_rf.pkl"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
