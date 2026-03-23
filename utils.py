"""Shared utilities and constants for Scri-Kitty."""

from pathlib import Path
from typing import Optional


# === File Upload Constants ===
MAX_FILE_SIZE_PPT = 500 * 1024 * 1024

ALLOWED_EXTENSIONS_PPT = {'ppt', 'pptx', 'doc', 'docx'}

PROCESS_TIMEOUT_SECONDS = 120

MIN_DIMENSION = 10
MAX_DIMENSION = 2000
MIN_QUALITY = 1
MAX_QUALITY = 100


def safe_filename(filename: str) -> str:
    """Sanitize filename to prevent path traversal attacks.
    
    Args:
        filename: The original filename to sanitize.
        
    Returns:
        A sanitized filename safe for filesystem use.
    """
    name = Path(filename).name
    safe_name = "".join(c if c.isalnum() or c in '._-' else '_' for c in name)
    if safe_name.startswith('.'):
        safe_name = '_' + safe_name
    return safe_name


def allowed_file(filename: str, allowed_extensions: set[str]) -> bool:
    """Check if file extension is allowed.
    
    Args:
        filename: The filename to check.
        allowed_extensions: Set of allowed file extensions.
        
    Returns:
        True if the file extension is allowed, False otherwise.
    """
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions
