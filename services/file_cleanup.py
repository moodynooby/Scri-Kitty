"""File cleanup service for managing temporary files."""

import os
import time
from pathlib import Path
import tempfile
from typing import List


# TTL for temporary files (in seconds)
# 1 hour = 3600 seconds
DEFAULT_TTL = 3600

# Directories to clean
TEMP_DIRS = [
    Path(tempfile.gettempdir()) / "scri-kitty" / "depixelize-uploads",
    Path(tempfile.gettempdir()) / "scri-kitty" / "depixelize-outputs",
    Path(tempfile.gettempdir()) / "scri-kitty" / "ppt-uploads",
    Path(tempfile.gettempdir()) / "scri-kitty" / "ppt-outputs",
    Path(tempfile.gettempdir()) / "scri-kitty" / "noise-outputs",
]


def cleanup_old_files(ttl_seconds: int = DEFAULT_TTL) -> dict:
    """
    Remove files older than TTL from temporary directories.
    
    Args:
        ttl_seconds: Time-to-live in seconds. Files older than this will be deleted.
    
    Returns:
        dict with 'deleted_count', 'deleted_size', and 'errors' keys
    """
    deleted_count = 0
    deleted_size = 0
    errors = []
    
    current_time = time.time()
    
    for directory in TEMP_DIRS:
        if not directory.exists():
            continue
        
        try:
            for filepath in directory.iterdir():
                if not filepath.is_file():
                    continue
                
                # Check file age
                file_mtime = filepath.stat().st_mtime
                file_age = current_time - file_mtime
                
                if file_age > ttl_seconds:
                    try:
                        file_size = filepath.stat().st_size
                        filepath.unlink()
                        deleted_count += 1
                        deleted_size += file_size
                    except Exception as e:
                        errors.append(f"Failed to delete {filepath}: {str(e)}")
        except Exception as e:
            errors.append(f"Failed to scan {directory}: {str(e)}")
    
    return {
        'deleted_count': deleted_count,
        'deleted_size': deleted_size,
        'deleted_size_formatted': f"{deleted_size / 1024:.1f} KB",
        'errors': errors,
    }


def cleanup_all_files() -> dict:
    """
    Remove ALL files from temporary directories.
    Use with caution - typically for shutdown cleanup.
    
    Returns:
        dict with 'deleted_count', 'deleted_size', and 'errors' keys
    """
    deleted_count = 0
    deleted_size = 0
    errors = []
    
    for directory in TEMP_DIRS:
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
    
    return {
        'deleted_count': deleted_count,
        'deleted_size': deleted_size,
        'deleted_size_formatted': f"{deleted_size / 1024:.1f} KB",
        'errors': errors,
    }


def get_temp_directory_stats() -> dict:
    """
    Get statistics about temporary directories.
    
    Returns:
        dict with directory stats
    """
    stats = []
    total_size = 0
    total_files = 0
    
    for directory in TEMP_DIRS:
        if not directory.exists():
            continue
        
        try:
            dir_size = 0
            dir_files = 0
            
            for filepath in directory.iterdir():
                if filepath.is_file():
                    dir_size += filepath.stat().st_size
                    dir_files += 1
            
            stats.append({
                'directory': str(directory),
                'file_count': dir_files,
                'size': dir_size,
                'size_formatted': f"{dir_size / 1024:.1f} KB",
            })
            
            total_size += dir_size
            total_files += dir_files
        except Exception:
            pass
    
    return {
        'directories': stats,
        'total_files': total_files,
        'total_size': total_size,
        'total_size_formatted': f"{total_size / 1024:.1f} KB",
    }
