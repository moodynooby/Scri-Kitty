"""Noise generator backend service."""

import uuid
from pathlib import Path
from typing import Optional
from dataclasses import dataclass

from PIL import Image
import numpy as np


# Constants
MIN_DIMENSION = 10
MAX_DIMENSION = 2000
MIN_QUALITY = 1
MAX_QUALITY = 100


@dataclass
class NoiseResult:
    """Represents a noise generation result."""
    success: bool
    output_url: Optional[str] = None
    size: Optional[int] = None
    error: Optional[str] = None


class NoiseGenerator:
    """Handles newspaper grain/noise texture generation."""

    def __init__(self, output_dir: Path):
        """Initialize the generator.

        Args:
            output_dir: Directory for generated noise textures
        """
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def validate_params(
        self,
        width: int,
        height: int,
        quality: int,
    ) -> tuple[bool, Optional[str]]:
        """Validate generation parameters.

        Args:
            width: Image width in pixels
            height: Image height in pixels
            quality: WebP quality (1-100)

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not (MIN_DIMENSION <= width <= MAX_DIMENSION):
            return False, f"Width must be between {MIN_DIMENSION} and {MAX_DIMENSION}"

        if not (MIN_DIMENSION <= height <= MAX_DIMENSION):
            return False, f"Height must be between {MIN_DIMENSION} and {MAX_DIMENSION}"

        if not (MIN_QUALITY <= quality <= MAX_QUALITY):
            return False, f"Quality must be between {MIN_QUALITY} and {MAX_QUALITY}"

        return True, None

    def generate_noise_texture(
        self,
        width: int,
        height: int,
        quality: int,
    ) -> NoiseResult:
        """Generate a newspaper grain texture.

        Args:
            width: Image width in pixels
            height: Image height in pixels
            quality: WebP quality (1-100)

        Returns:
            NoiseResult with success status and file info
        """
        try:
            unique_id = str(uuid.uuid4())[:8]
            output_filename = f"{unique_id}_noise.webp"
            output_path = self.output_dir / output_filename

            # Generate random noise pixels
            pixels = np.random.randint(200, 256, size=(height, width), dtype=np.uint8)
            img = Image.fromarray(pixels, mode="L")
            img.save(str(output_path), "WEBP", quality=quality)

            size = output_path.stat().st_size

            return NoiseResult(
                success=True,
                output_url=f"/download/{output_filename}",
                size=size,
            )

        except Exception as e:
            return NoiseResult(
                success=False,
                error=str(e),
            )

    def get_texture_path(self, filename: str) -> Optional[Path]:
        """Get path to a generated texture.

        Args:
            filename: Name of the texture file

        Returns:
            Path to file or None if not found
        """
        filepath = self.output_dir / filename
        if filepath.exists():
            return filepath
        return None
