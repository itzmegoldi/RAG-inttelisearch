"""File handling utilities."""

import hashlib
import mimetypes
from pathlib import Path
from typing import Optional

from app.core.exceptions import FileValidationException
from app.core.logging import get_logger

logger = get_logger(__name__)


def get_file_extension(filename: str) -> str:
    """Extract file extension from filename."""
    return Path(filename).suffix.lower()


def validate_file_type(filename: str, allowed_extensions: Optional[list[str]] = None) -> None:
    """Validate that file has an allowed extension.

    Args:
        filename: Name of the file to validate
        allowed_extensions: List of allowed extensions (e.g., ['.pdf', '.docx'])
                           If None, allows common document types

    Raises:
        FileValidationException: If file extension is not allowed
    """
    if allowed_extensions is None:
        allowed_extensions = [".pdf", ".docx", ".doc", ".txt", ".md", ".csv"]

    extension = get_file_extension(filename)
    if extension not in allowed_extensions:
        raise FileValidationException(
            f"File type '{extension}' is not allowed. Allowed types: {', '.join(allowed_extensions)}"
        )


def sanitize_filename(filename: str) -> str:
    """Sanitize filename to remove unsafe characters.

    Args:
        filename: Original filename

    Returns:
        Sanitized filename safe for filesystem use
    """
    # Remove or replace unsafe characters
    unsafe_chars = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
    sanitized = filename
    for char in unsafe_chars:
        sanitized = sanitized.replace(char, '_')

    # Remove leading/trailing spaces and dots
    sanitized = sanitized.strip(' .')

    # Ensure filename is not empty
    if not sanitized:
        sanitized = "unnamed_file"

    return sanitized


def generate_file_path(base_dir: Path, filename: str, file_id: Optional[str] = None) -> Path:
    """Generate a safe file path for storing downloaded files.

    Args:
        base_dir: Base directory for file storage
        filename: Original filename
        file_id: Optional file ID to include in path for uniqueness

    Returns:
        Path object for the file
    """
    # Sanitize filename
    safe_filename = sanitize_filename(filename)

    # If file_id is provided, use it to create a unique subdirectory
    if file_id:
        # Use first few characters of file_id hash for subdirectory
        file_hash = hashlib.md5(file_id.encode()).hexdigest()[:8]
        file_dir = base_dir / file_hash
        file_dir.mkdir(parents=True, exist_ok=True)
        return file_dir / safe_filename

    return base_dir / safe_filename


def get_file_mime_type(file_path: Path) -> str:
    """Get MIME type for a file.

    Args:
        file_path: Path to the file

    Returns:
        MIME type string
    """
    mime_type, _ = mimetypes.guess_type(str(file_path))
    return mime_type or "application/octet-stream"


def ensure_directory_exists(directory: Path) -> None:
    """Ensure a directory exists, creating it if necessary.

    Args:
        directory: Directory path to ensure exists
    """
    directory.mkdir(parents=True, exist_ok=True)

