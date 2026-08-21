"""Application settings.

Every value can be overridden with an `MDH_`-prefixed environment variable,
for example `MDH_MAX_UPLOAD_BYTES=1048576`.
"""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="MDH_")

    app_name: str = "ML Dataset Health API"
    version: str = "0.1.0"

    # Upload limits
    max_upload_bytes: int = 50 * 1024 * 1024
    allowed_extensions: tuple[str, ...] = (".csv", ".json")

    # Storage
    database_path: Path = Path("reports.db")

    # Profiling thresholds
    outlier_iqr_multiplier: float = 1.5
    high_correlation_threshold: float = 0.95
    identifier_unique_ratio: float = 0.9


settings = Settings()
