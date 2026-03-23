"""Shared configuration for Scri-Kitty tools."""

from pathlib import Path
import tempfile


# === File Processing Constants ===

# PPT to PDF
MAX_FILE_SIZE_PPT = 500 * 1024 * 1024  # 500MB
ALLOWED_EXTENSIONS_PPT = {'ppt', 'pptx', 'doc', 'docx'}
PROCESS_TIMEOUT_SECONDS = 120

# Depixelize
MAX_FILE_SIZE_DEPIX = 10 * 1024 * 1024  # 10MB
ALLOWED_EXTENSIONS_DEPIX = {'png', 'jpg', 'jpeg', 'webp'}

# Noise Generator
MIN_DIMENSION = 10
MAX_DIMENSION = 2000
MIN_QUALITY = 1
MAX_QUALITY = 100

# Cleanup
CLEANUP_TTL_SECONDS = 3600  # 1 hour

# Temp directories
TEMP_BASE = Path(tempfile.gettempdir()) / "scri-kitty"

TEMP_DIRS = {
    "ppt_uploads": TEMP_BASE / "ppt-uploads",
    "ppt_outputs": TEMP_BASE / "ppt-outputs",
    "depixelize_uploads": TEMP_BASE / "depixelize-uploads",
    "depixelize_outputs": TEMP_BASE / "depixelize-outputs",
    "noise_outputs": TEMP_BASE / "noise-outputs",
}

# Application info
APP_NAME = "Scri-Kitty"
APP_VERSION = "0.2.0"
