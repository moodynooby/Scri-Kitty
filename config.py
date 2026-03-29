"""Shared configuration for Scri-Kitty tools."""

import os
import tempfile
from pathlib import Path

MAX_FILE_SIZE_CONVERTER = int(os.environ.get("MAX_FILE_SIZE_MB", 50)) * 1024 * 1024
MAX_FILE_SIZE_DEPIX = 10 * 1024 * 1024

INPUT_FORMATS_CONVERTER = {
    "docx",
    "doc",
    "odt",
    "rtf",
    "txt",
    "html",
    "htm",
    "xml",
    "xls",
    "xlsx",
    "ods",
    "csv",
    "ppt",
    "pptx",
    "odp",
    "pdf",
}

ALLOWED_EXTENSIONS_DEPIX = {"png", "jpg", "jpeg", "webp"}

MIN_DIMENSION = 10
MAX_DIMENSION = 2000
MIN_QUALITY = 1
MAX_QUALITY = 100

CLEANUP_TTL_SECONDS = 3600

TEMP_BASE = Path(tempfile.gettempdir()) / "scri-kitty"

TEMP_DIRS = {
    "converter_uploads": TEMP_BASE / "converter-uploads",
    "converter_outputs": TEMP_BASE / "converter-outputs",
    "depixelize_uploads": TEMP_BASE / "depixelize-uploads",
    "depixelize_outputs": TEMP_BASE / "depixelize-outputs",
    "noise_outputs": TEMP_BASE / "noise-outputs",
}

APP_NAME = "Scri-Kitty"
APP_VERSION = "0.3.0"
