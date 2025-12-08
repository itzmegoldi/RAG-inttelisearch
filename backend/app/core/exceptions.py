"""Custom exception classes for the application."""


class IntelliSearchException(Exception):
    """Base exception for IntelliSearch application."""

    def __init__(self, message: str, details: dict | None = None):
        """Initialize exception with message and optional details."""
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class GoogleDriveException(IntelliSearchException):
    """Exception raised for Google Drive API errors."""

    pass


class ConfluenceException(IntelliSearchException):
    """Exception raised for Confluence API errors."""

    pass


class FileDownloadException(IntelliSearchException):
    """Exception raised for file download errors."""

    pass


class FileValidationException(IntelliSearchException):
    """Exception raised for file validation errors."""

    pass


class ConfigurationException(IntelliSearchException):
    """Exception raised for configuration errors."""

    pass
