from functools import lru_cache
from typing import Any
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Core Flask Settings
    SECRET_KEY: str = "change-me-in-production"
    DEBUG: bool = False
    TESTING: bool = False

    # MongoDB Settings
    MONGODB_HOST: str = "mongodb://mongo:27017/siem"

    # Redis & Streaming Settings
    REDIS_URL: str = "redis://redis:6379/0"
    STREAM_KEY: str = "siem:logs:stream"
    CONSUMER_GROUP: str = "siem-correlation-group"
    CONSUMER_NAME: str = "worker-1"

    # Correlation Engine Tuning
    CORRELATION_COOLDOWN_SECONDS: int = 300
    STREAM_READ_COUNT: int = 10
    STREAM_BLOCK_MS: int = 2000

    # Rate Limiting
    RATELIMIT_DEFAULT: str = "200 per minute"
    RATELIMIT_AUTH: str = "10 per minute"

    def flask_config(self) -> dict[str, Any]:
        """Translate Pydantic settings into Flask's uppercase config dictionary."""
        return {
            "SECRET_KEY": self.SECRET_KEY,
            "DEBUG": self.DEBUG,
            "TESTING": self.TESTING,
            "MONGODB_SETTINGS": {
                "host": self.MONGODB_HOST,
            },
            "REDIS_URL": self.REDIS_URL,
            "STREAM_KEY": self.STREAM_KEY,
            "CONSUMER_GROUP": self.CONSUMER_GROUP,
            "CONSUMER_NAME": self.CONSUMER_NAME,
            "CORRELATION_COOLDOWN_SECONDS": self.CORRELATION_COOLDOWN_SECONDS,
            "STREAM_READ_COUNT": self.STREAM_READ_COUNT,
            "STREAM_BLOCK_MS": self.STREAM_BLOCK_MS,
            "RATELIMIT_DEFAULT": self.RATELIMIT_DEFAULT,
            "RATELIMIT_AUTH": self.RATELIMIT_AUTH,
            "RATELIMIT_STORAGE_URI": self.REDIS_URL,
        }


@lru_cache
def get_settings() -> Settings:
    """Return a cached singleton instance of application settings."""
    return Settings()
