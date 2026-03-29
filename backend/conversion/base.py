"""Base conversion types and interfaces."""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class ConversionResult:
    """Result of a conversion operation."""

    success: bool
    output_path: Optional[Path] = None
    output_name: str = ""
    error: Optional[str] = None
    warnings: list[str] = None

    def __post_init__(self):
        if self.warnings is None:
            self.warnings = []

    @property
    def has_warnings(self) -> bool:
        return len(self.warnings) > 0


class ConversionError(Exception):
    """Base exception for conversion errors."""

    pass


class UnsupportedFormatError(ConversionError):
    """Raised when format is not supported."""

    pass


class ConversionTimeoutError(ConversionError):
    """Raised when conversion times out."""

    pass


class FileSizeLimitError(ConversionError):
    """Raised when file exceeds size limit."""

    pass
