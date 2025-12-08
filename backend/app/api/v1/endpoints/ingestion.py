"""Ingestion API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Path, status

from app.config import settings
from app.core.exceptions import (
    ConfigurationException,
    FileDownloadException,
    FileValidationException,
    GoogleDriveException,
)
from app.core.logging import get_logger
from app.models.schemas import DownloadRequest, DownloadResponse, ErrorResponse, IngestionSource
from app.services.ingestion_service_factory import get_ingestion_service
from app.utils.file_utils import generate_file_path, validate_file_type

logger = get_logger(__name__)

router = APIRouter(prefix="/ingestion", tags=["ingestion"])


@router.post(
    "/{source}/download",
    response_model=DownloadResponse,
    status_code=status.HTTP_200_OK,
    responses={
        400: {"model": ErrorResponse, "description": "Bad request"},
        404: {"model": ErrorResponse, "description": "File not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
)
async def download_file(
    source: IngestionSource = Path(..., description="Ingestion source (e.g., google-drive, confluence)"),
    request: DownloadRequest = ...,
) -> DownloadResponse:
    """Download a file from the specified source.

    Args:
        source: The ingestion source (google-drive, confluence, etc.)
        request: Download request containing file_id and file_name

    Returns:
        DownloadResponse with file information and local path

    Raises:
        HTTPException: If download fails
    """
    try:
        # Validate file type
        validate_file_type(request.file_name)

        # Get the appropriate ingestion service
        ingestion_service = get_ingestion_service(source)

        # Generate destination path
        destination_path = generate_file_path(
            base_dir=settings.uploads_dir,
            filename=request.file_name,
            file_id=request.file_id,
        )

        # Download file from the source
        downloaded_path = ingestion_service.download_file(
            file_id=request.file_id,
            destination_path=destination_path,
            original_filename=request.file_name,
        )

        logger.info(
            f"Successfully downloaded file from {source.value}: {request.file_name} "
            f"(ID: {request.file_id}) to {downloaded_path}"
        )

        return DownloadResponse(
            source=source.value,
            file_id=request.file_id,
            file_name=request.file_name,
            status="success",
            local_path=str(downloaded_path),
        )

    except FileValidationException as e:
        logger.warning(f"File validation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": str(e.message), "details": e.details},
        ) from e

    except GoogleDriveException as e:
        logger.error(f"Google Drive error: {str(e)}")
        status_code = status.HTTP_404_NOT_FOUND if "not found" in str(e).lower() else status.HTTP_500_INTERNAL_SERVER_ERROR
        raise HTTPException(
            status_code=status_code,
            detail={"error": str(e.message), "details": e.details},
        ) from e

    except FileDownloadException as e:
        logger.error(f"File download error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": str(e.message), "details": e.details},
        ) from e

    except ConfigurationException as e:
        logger.error(f"Configuration error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": str(e.message), "details": e.details},
        ) from e

    except Exception as e:
        logger.exception(f"Unexpected error during file download: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "An unexpected error occurred", "details": {"message": str(e)}},
        ) from e


@router.get("/sources", response_model=list[str], tags=["ingestion"])
async def get_supported_sources() -> list[str]:
    """Get list of supported ingestion sources.

    Returns:
        List of supported source names
    """
    from app.services.ingestion_service_factory import IngestionServiceFactory

    sources = IngestionServiceFactory.get_supported_sources()
    return [source.value for source in sources]
