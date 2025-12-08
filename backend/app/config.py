"""Application configuration using Pydantic Settings."""

from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = Field(default="IntelliSearch RAG Backend", description="Application name")
    debug: bool = Field(default=False, description="Debug mode")
    log_level: str = Field(default="INFO", description="Logging level")

    # Database
    database_url: str = Field(
        default="postgresql://raguser:ragpass@postgres:5432/ragdb",
        description="PostgreSQL database URL",
    )

    # Qdrant
    qdrant_host: str = Field(default="qdrant", description="Qdrant host")
    qdrant_port: int = Field(default=6333, description="Qdrant port")

    # Google Drive
    google_drive_credentials_path: Optional[str] = Field(
        default=None,
        description="Path to Google Drive service account credentials JSON file",
    )

    # File Storage
    uploads_dir: Path = Field(
        default=Path("./uploads"),
        description="Directory for storing downloaded files",
    )

    def __init__(self, **kwargs):
        """Initialize settings and create uploads directory if it doesn't exist."""
        super().__init__(**kwargs)
        # Ensure uploads directory exists
        self.uploads_dir.mkdir(parents=True, exist_ok=True)

    @property
    def qdrant_url(self) -> str:
        """Get Qdrant URL."""
        return f"http://{self.qdrant_host}:{self.qdrant_port}"


# Global settings instance
settings = Settings()

