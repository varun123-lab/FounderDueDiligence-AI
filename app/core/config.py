import os
from functools import lru_cache

from dotenv import load_dotenv


load_dotenv()


def _bool_env(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.lower() in {"1", "true", "yes", "on"}


def _list_env(name: str, default: list[str]) -> list[str]:
    value = os.getenv(name)
    if not value:
        return default
    return [item.strip() for item in value.split(",") if item.strip()]


class Settings:
    app_name: str = os.getenv("APP_NAME", "FounderDueDiligence AI")
    app_env: str = os.getenv("APP_ENV", "local")
    app_version: str = os.getenv("APP_VERSION", "0.2.0")
    database_path: str = os.getenv("DATABASE_PATH", "data/founder_diligence.db")
    allowed_origins: list[str] = _list_env(
        "ALLOWED_ORIGINS",
        ["http://localhost:5173", "http://127.0.0.1:5173"],
    )
    app_api_key: str | None = os.getenv("APP_API_KEY")
    require_openai: bool = _bool_env("REQUIRE_OPENAI", False)
    max_upload_mb: int = int(os.getenv("MAX_UPLOAD_MB", "25"))
    investment_disclaimer: str = os.getenv(
        "INVESTMENT_DISCLAIMER",
        (
            "This is AI-assisted first-pass diligence, not investment, legal, tax, or financial advice. "
            "All outputs require independent verification by a qualified investor before any decision."
        ),
    )

    @property
    def api_auth_enabled(self) -> bool:
        return bool(self.app_api_key)

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()
