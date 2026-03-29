"""Shared utilities and constants for Scri-Kitty."""

from pathlib import Path


def safe_filename(filename: str) -> str:
    name = Path(filename).name
    safe_name = "".join(c if c.isalnum() or c in "._-" else "_" for c in name)
    if safe_name.startswith("."):
        safe_name = "_" + safe_name
    return safe_name


def allowed_file(filename: str, allowed_extensions: set[str]) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_extensions


def format_file_size(size_bytes: int) -> str:
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / 1024 / 1024:.1f} MB"
    else:
        return f"{size_bytes / 1024 / 1024 / 1024:.1f} GB"
