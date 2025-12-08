"""Base class for ingestion services."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

from app.core.exceptions import FileDownloadException


class BaseIngestionService(ABC):
    """Abstract base class for all ingestion services."""

    @abstractmethod
    def download_file(
        self, file_id: str, destination_path: Path, original_filename: Optional[str] = None
    ) -> Path:
        """Download a file from the source system.

        Args:
            file_id: File identifier in the source system
            destination_path: Local path where file should be saved
            original_filename: Original filename (for logging)

        Returns:
            Path to the downloaded file

        Raises:
            FileDownloadException: If download fails
        """
        pass

    @abstractmethod
    def get_file_info(self, file_id: str) -> dict:
        """Get file metadata from the source system.

        Args:
            file_id: File identifier in the source system

        Returns:
            Dictionary containing file metadata

        Raises:
            FileDownloadException: If file info cannot be retrieved
        """
        pass

    @property
    @abstractmethod
    def source_name(self) -> str:
        """Get the name of the source system."""
        pass

