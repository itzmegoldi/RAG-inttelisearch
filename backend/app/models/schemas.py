"""Pydantic models for API request/response validation."""

from enum import Enum

from pydantic import BaseModel, Field


class IngestionSource(str, Enum):
    """Supported ingestion sources."""

    GOOGLE_DRIVE = "google-drive"
    CONFLUENCE = "confluence"
    # Add more sources as needed
    # SLACK = "slack"
    # SHAREPOINT = "sharepoint"


class DownloadRequest(BaseModel):
    """Request model for file download endpoint."""

    file_id: str = Field(..., description="File ID from the source system", min_length=1)
    file_name: str = Field(..., description="Name of the file", min_length=1)

    model_config = {"json_schema_extra": {"example": {"file_id": "1a2b3c4d5e6f7g8h9i0j", "file_name": "document.pdf"}}}


class DownloadResponse(BaseModel):
    """Response model for file download endpoint."""

    source: str = Field(..., description="Source system")
    file_id: str = Field(..., description="File ID from source system")
    file_name: str = Field(..., description="Name of the file")
    status: str = Field(..., description="Download status")
    local_path: str = Field(..., description="Local path where file was saved")

    model_config = {
        "json_schema_extra": {
            "example": {
                "source": "google-drive",
                "file_id": "1a2b3c4d5e6f7g8h9i0j",
                "file_name": "document.pdf",
                "status": "success",
                "local_path": "/app/uploads/abc12345/document.pdf",
            }
        }
    }


class ErrorResponse(BaseModel):
    """Error response model."""

    error: str = Field(..., description="Error message")
    details: dict = Field(default_factory=dict, description="Additional error details")

    model_config = {
        "json_schema_extra": {
            "example": {
                "error": "File not found in Google Drive",
                "details": {"file_id": "1a2b3c4d5e6f7g8h9i0j"},
            }
        }
    }
