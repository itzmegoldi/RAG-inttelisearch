"""Google Drive service for downloading files."""

import json
from pathlib import Path
from typing import Optional

from google.auth.exceptions import GoogleAuthError
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaIoBaseDownload

from app.config import settings
from app.core.exceptions import ConfigurationException, FileDownloadException, GoogleDriveException
from app.core.logging import get_logger
from app.models.schemas import IngestionSource
from app.services.base_ingestion_service import BaseIngestionService
from app.utils.file_utils import ensure_directory_exists, generate_file_path

logger = get_logger(__name__)


class GoogleDriveService(BaseIngestionService):
    """Service for interacting with Google Drive API."""

    def __init__(self, credentials_path: Optional[str] = None):
        """Initialize Google Drive service.

        Args:
            credentials_path: Path to service account credentials JSON file.
                             If None, uses settings.google_drive_credentials_path

        Raises:
            ConfigurationException: If credentials are not configured
        """
        self.credentials_path = credentials_path or settings.google_drive_credentials_path

        if not self.credentials_path:
            raise ConfigurationException(
                "Google Drive credentials path not configured. "
                "Set GOOGLE_DRIVE_CREDENTIALS_PATH environment variable."
            )

        if not Path(self.credentials_path).exists():
            raise ConfigurationException(
                f"Google Drive credentials file not found: {self.credentials_path}"
            )

        self._service: Optional[object] = None
        self._initialize_service()

    def _initialize_service(self) -> None:
        """Initialize Google Drive API service."""
        try:
            # Load credentials
            credentials = service_account.Credentials.from_service_account_file(
                self.credentials_path,
                scopes=["https://www.googleapis.com/auth/drive.readonly"],
            )

            # Build the service
            self._service = build("drive", "v3", credentials=credentials, cache_discovery=False)
            logger.info("Google Drive service initialized successfully")

        except GoogleAuthError as e:
            raise ConfigurationException(f"Failed to authenticate with Google Drive: {str(e)}") from e
        except Exception as e:
            raise ConfigurationException(f"Failed to initialize Google Drive service: {str(e)}") from e

    def download_file(
        self, file_id: str, destination_path: Path, original_filename: Optional[str] = None
    ) -> Path:
        """Download a file from Google Drive.

        Args:
            file_id: Google Drive file ID
            destination_path: Local path where file should be saved
            original_filename: Original filename (for logging)

        Returns:
            Path to the downloaded file

        Raises:
            GoogleDriveException: If file cannot be found or accessed
            FileDownloadException: If download fails
        """
        try:
            # Ensure destination directory exists
            ensure_directory_exists(destination_path.parent)

            # Get file metadata
            try:
                file_metadata = self._service.files().get(fileId=file_id, fields="name, mimeType").execute()
                file_name = file_metadata.get("name", original_filename or "unknown")
                mime_type = file_metadata.get("mimeType", "")

                logger.info(f"Downloading file '{file_name}' (ID: {file_id}, MIME: {mime_type})")

            except HttpError as e:
                if e.resp.status == 404:
                    raise GoogleDriveException(f"File not found in Google Drive: {file_id}") from e
                elif e.resp.status == 403:
                    raise GoogleDriveException(
                        f"Access denied to file in Google Drive: {file_id}. "
                        "Check service account permissions."
                    ) from e
                else:
                    raise GoogleDriveException(
                        f"Failed to get file metadata from Google Drive: {str(e)}"
                    ) from e

            # Download file
            # For Google Workspace files (Docs, Sheets, Slides), we need to export them
            if mime_type.startswith("application/vnd.google-apps"):
                # Export Google Workspace files
                export_mime_type = self._get_export_mime_type(mime_type)
                request = self._service.files().export_media(fileId=file_id, mimeType=export_mime_type)
            else:
                # Download regular files
                request = self._service.files().get_media(fileId=file_id)

            # Download to file
            with open(destination_path, "wb") as f:
                downloader = MediaIoBaseDownload(f, request)
                done = False
                while not done:
                    status, done = downloader.next_chunk()
                    if status:
                        logger.debug(f"Download progress: {int(status.progress() * 100)}%")

            logger.info(f"Successfully downloaded file to {destination_path}")
            return destination_path

        except GoogleDriveException:
            raise
        except HttpError as e:
            raise GoogleDriveException(f"Google Drive API error: {str(e)}") from e
        except IOError as e:
            raise FileDownloadException(f"Failed to write file to disk: {str(e)}") from e
        except Exception as e:
            raise FileDownloadException(f"Unexpected error during file download: {str(e)}") from e

    def _get_export_mime_type(self, google_mime_type: str) -> str:
        """Get export MIME type for Google Workspace files.

        Args:
            google_mime_type: Google Workspace MIME type

        Returns:
            Export MIME type
        """
        export_mapping = {
            "application/vnd.google-apps.document": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",  # noqa: E501
            "application/vnd.google-apps.spreadsheet": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",  # noqa: E501
            "application/vnd.google-apps.presentation": "application/vnd.openxmlformats-officedocument.presentationml.presentation",  # noqa: E501
        }

        return export_mapping.get(google_mime_type, "application/pdf")

    def get_file_info(self, file_id: str) -> dict:
        """Get file metadata from Google Drive.

        Args:
            file_id: Google Drive file ID

        Returns:
            Dictionary containing file metadata

        Raises:
            GoogleDriveException: If file cannot be accessed
        """
        try:
            file_metadata = (
                self._service.files()
                .get(fileId=file_id, fields="id, name, mimeType, size, modifiedTime, createdTime")
                .execute()
            )
            return file_metadata
        except HttpError as e:
            if e.resp.status == 404:
                raise GoogleDriveException(f"File not found in Google Drive: {file_id}") from e
            elif e.resp.status == 403:
                raise GoogleDriveException(
                    f"Access denied to file in Google Drive: {file_id}. "
                    "Check service account permissions."
                ) from e
            else:
                raise GoogleDriveException(f"Failed to get file info from Google Drive: {str(e)}") from e

    @property
    def source_name(self) -> str:
        """Get the name of the source system."""
        return IngestionSource.GOOGLE_DRIVE.value


def get_google_drive_service() -> GoogleDriveService:
    """Get a Google Drive service instance.

    Returns:
        GoogleDriveService instance
    """
    return GoogleDriveService()

