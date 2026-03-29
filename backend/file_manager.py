"""File management and cleanup backend service."""

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

# Default TTL: 1 hour
DEFAULT_TTL_SECONDS = 3600


@dataclass
class CleanupResult:
    """Represents a cleanup operation result."""
    deleted_count: int
    deleted_size: int
    errors: list[str]

    @property
    def deleted_size_formatted(self) -> str:
        """Get human-readable size string."""
        return f"{self.deleted_size / 1024:.1f} KB"


class FileManager:
    """Manages temporary files and cleanup operations."""

    def __init__(
        self,
        directories: dict[str, Path],
        ttl_seconds: int = DEFAULT_TTL_SECONDS,
    ):
        """Initialize the file manager.

        Args:
            directories: Dictionary of directory names to Path objects
            ttl_seconds: Time-to-live for temporary files in seconds
        """
        self.directories = directories
        self.ttl_seconds = ttl_seconds

    def cleanup_old_files(self, directory_name: Optional[str] = None) -> CleanupResult:
        """Remove files older than TTL from directories.

        Args:
            directory_name: Specific directory to clean, or None for all

        Returns:
            CleanupResult with deletion statistics
        """
        deleted_count = 0
        deleted_size = 0
        errors = []
        current_time = time.time()

        directories_to_clean = (
            {directory_name: self.directories[directory_name]}
            if directory_name
            else self.directories
        )

        for directory in directories_to_clean.values():
            if not directory.exists():
                continue

            try:
                for filepath in directory.iterdir():
                    if not filepath.is_file():
                        continue

                    file_age = current_time - filepath.stat().st_mtime

                    if file_age > self.ttl_seconds:
                        try:
                            file_size = filepath.stat().st_size
                            filepath.unlink()
                            deleted_count += 1
                            deleted_size += file_size
                        except Exception as e:
                            errors.append(f"Failed to delete {filepath}: {str(e)}")
            except Exception as e:
                errors.append(f"Failed to scan {directory}: {str(e)}")

        return CleanupResult(
            deleted_count=deleted_count,
            deleted_size=deleted_size,
            errors=errors,
        )

    def cleanup_all_files(self, directory_name: Optional[str] = None) -> CleanupResult:
        """Remove ALL files from directories.

        Args:
            directory_name: Specific directory to clean, or None for all

        Returns:
            CleanupResult with deletion statistics
        """
        deleted_count = 0
        deleted_size = 0
        errors = []

        directories_to_clean = (
            {directory_name: self.directories[directory_name]}
            if directory_name
            else self.directories
        )

        for directory in directories_to_clean.values():
            if not directory.exists():
                continue

            try:
                for filepath in directory.iterdir():
                    if not filepath.is_file():
                        continue

                    try:
                        file_size = filepath.stat().st_size
                        filepath.unlink()
                        deleted_count += 1
                        deleted_size += file_size
                    except Exception as e:
                        errors.append(f"Failed to delete {filepath}: {str(e)}")
            except Exception as e:
                errors.append(f"Failed to scan {directory}: {str(e)}")

        return CleanupResult(
            deleted_count=deleted_count,
            deleted_size=deleted_size,
            errors=errors,
        )

    def get_directory_stats(self, directory_name: str) -> dict:
        """Get statistics for a specific directory.

        Args:
            directory_name: Name of the directory

        Returns:
            Dictionary with file count, total size, and oldest file age
        """
        directory = self.directories.get(directory_name)
        if not directory or not directory.exists():
            return {
                'file_count': 0,
                'total_size': 0,
                'oldest_file_age': 0,
            }

        file_count = 0
        total_size = 0
        oldest_age = 0
        current_time = time.time()

        try:
            for filepath in directory.iterdir():
                if not filepath.is_file():
                    continue

                file_count += 1
                total_size += filepath.stat().st_size
                file_age = current_time - filepath.stat().st_mtime
                oldest_age = max(oldest_age, file_age)
        except Exception:
            pass

        return {
            'file_count': file_count,
            'total_size': total_size,
            'total_size_formatted': f"{total_size / 1024:.1f} KB",
            'oldest_file_age': oldest_age,
        }
