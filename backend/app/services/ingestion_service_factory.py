"""Factory for creating ingestion services based on source."""

from app.core.exceptions import ConfigurationException
from app.core.logging import get_logger
from app.models.schemas import IngestionSource
from app.services.base_ingestion_service import BaseIngestionService
from app.services.google_drive_service import GoogleDriveService

logger = get_logger(__name__)


class IngestionServiceFactory:
    """Factory for creating ingestion services."""

    _services: dict[IngestionSource, type[BaseIngestionService]] = {
        IngestionSource.GOOGLE_DRIVE: GoogleDriveService,
        # Add more services as they are implemented
        # IngestionSource.CONFLUENCE: ConfluenceService,
    }

    @classmethod
    def get_service(cls, source: IngestionSource) -> BaseIngestionService:
        """Get an ingestion service for the specified source.

        Args:
            source: The ingestion source

        Returns:
            An instance of the appropriate ingestion service

        Raises:
            ConfigurationException: If the source is not supported
        """
        service_class = cls._services.get(source)

        if service_class is None:
            supported_sources = [s.value for s in cls._services.keys()]
            raise ConfigurationException(
                f"Unsupported ingestion source: {source.value}. "
                f"Supported sources: {', '.join(supported_sources)}"
            )

        try:
            service = service_class()
            logger.debug(f"Created {source.value} ingestion service")
            return service
        except Exception as e:
            raise ConfigurationException(
                f"Failed to initialize {source.value} ingestion service: {str(e)}"
            ) from e

    @classmethod
    def register_service(cls, source: IngestionSource, service_class: type[BaseIngestionService]) -> None:
        """Register a new ingestion service.

        Args:
            source: The ingestion source
            service_class: The service class to register
        """
        cls._services[source] = service_class
        logger.info(f"Registered ingestion service for source: {source.value}")

    @classmethod
    def get_supported_sources(cls) -> list[IngestionSource]:
        """Get list of supported ingestion sources.

        Returns:
            List of supported ingestion sources
        """
        return list(cls._services.keys())


def get_ingestion_service(source: IngestionSource) -> BaseIngestionService:
    """Get an ingestion service for the specified source.

    Args:
        source: The ingestion source

    Returns:
        An instance of the appropriate ingestion service
    """
    return IngestionServiceFactory.get_service(source)

