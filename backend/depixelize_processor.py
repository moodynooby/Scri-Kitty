"""Depixelization backend service."""

import asyncio
import uuid
from pathlib import Path
from typing import Optional
from dataclasses import dataclass

from utils import safe_filename, allowed_file


# Constants
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}
PROCESS_TIMEOUT_SECONDS = 120

# Available search images for depixelization
SEARCH_IMAGES = [
    "debruinseq_notepad_Windows10_closeAndSpaced.png",
    "debruinseq_notepad_Windows10_close.png",
    "debruinseq_notepad_Windows10_spaced.png",
    "debruinseq_notepad_Windows7_close.png",
    "debruin_sublime_Linux_small.png",
]


@dataclass
class DepixelizeResult:
    """Represents a depixelization result."""
    success: bool
    search_image: str
    output_url: Optional[str] = None
    error: Optional[str] = None


@dataclass
class SearchImage:
    """Represents a search image option."""
    filename: str
    display_name: str
    thumbnail_url: str


class DepixelizeProcessor:
    """Handles image depixelization processing."""

    def __init__(self, upload_dir: Path, output_dir: Path, base_dir: Path):
        """Initialize the processor.

        Args:
            upload_dir: Directory for uploaded images
            output_dir: Directory for processed results
            base_dir: Base directory of the application
        """
        self.upload_dir = upload_dir
        self.output_dir = output_dir
        self.base_dir = base_dir
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def validate_file(self, filename: str, content_size: int) -> tuple[bool, Optional[str]]:
        """Validate file extension and size.

        Args:
            filename: The filename to validate
            content_size: Size of file content in bytes

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not allowed_file(filename, ALLOWED_EXTENSIONS):
            return False, f"Invalid file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"

        if content_size > MAX_FILE_SIZE:
            return False, f"File too large. Maximum size: {MAX_FILE_SIZE // 1024 // 1024}MB"

        return True, None

    async def save_image(self, filename: str, content: bytes) -> Path:
        """Save uploaded image.

        Args:
            filename: Original filename
            content: File content as bytes

        Returns:
            Path to saved file
        """
        unique_id = str(uuid.uuid4())[:8]
        safe_name = safe_filename(filename)
        stored_filename = f"{unique_id}_{safe_name}"
        filepath = self.upload_dir / stored_filename

        filepath.write_bytes(content)
        return filepath

    def get_search_images(self) -> list[SearchImage]:
        """Get list of available search images.

        Returns:
            List of SearchImage objects
        """
        images = []
        search_dir = self.base_dir / "services" / "Depixelization_poc" / "images" / "searchimages"

        for img_name in SEARCH_IMAGES:
            img_path = search_dir / img_name
            if img_path.exists():
                # Create a friendly display name
                display_name = (
                    img_name
                    .replace("debruin", "")
                    .replace("debruinseq", "")
                    .replace("_", " ")
                    .replace(".png", "")
                    .strip()
                )
                display_name = display_name.title()
                images.append(SearchImage(
                    filename=img_name,
                    display_name=display_name,
                    thumbnail_url=f"/thumbnail/{img_name}",
                ))

        return images

    async def process_image(self, image_path: Path) -> list[DepixelizeResult]:
        """Process an image using all available search images.

        Args:
            image_path: Path to the uploaded pixelated image

        Returns:
            List of DepixelizeResult objects
        """
        search_dir = self.base_dir / "services" / "Depixelization_poc" / "images" / "searchimages"
        depix_script = self.base_dir / "services" / "Depixelization_poc" / "depix.py"

        if not depix_script.exists():
            return [DepixelizeResult(
                success=False,
                search_image="",
                error="Depixelization script not found",
            )]

        unique_id = image_path.stem.split('_')[0] if '_' in image_path.stem else str(uuid.uuid4())[:8]

        # Build tasks for all search images
        tasks = []
        for img_name in SEARCH_IMAGES:
            search_path = search_dir / img_name
            if not search_path.exists():
                continue

            output_filename = f"{unique_id}_{img_name.replace('.png', '')}.png"
            output_path = self.output_dir / output_filename

            cmd = [
                "python3",
                str(depix_script),
                "-p", str(image_path),
                "-s", str(search_path),
                "-o", str(output_path),
            ]
            tasks.append((img_name, cmd, output_path))

        # Run all depixelization processes in parallel
        async def run_depixelize(img_name: str, cmd: list, output_path: Path) -> DepixelizeResult:
            try:
                process = await asyncio.create_subprocess_exec(
                    *cmd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                )
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=PROCESS_TIMEOUT_SECONDS,
                )

                if process.returncode == 0 and output_path.exists():
                    return DepixelizeResult(
                        success=True,
                        search_image=img_name,
                        output_url=f"/download/{output_path.name}",
                    )
                else:
                    error_msg = stderr.decode() if stderr else "Unknown error"
                    return DepixelizeResult(
                        success=False,
                        search_image=img_name,
                        error=error_msg.strip(),
                    )
            except asyncio.TimeoutError:
                process.kill()
                await process.wait()
                return DepixelizeResult(
                    success=False,
                    search_image=img_name,
                    error=f"Process timeout ({PROCESS_TIMEOUT_SECONDS}s)",
                )

        results = await asyncio.gather(*[run_depixelize(*task) for task in tasks])
        return list(results)

    def get_result_path(self, filename: str) -> Optional[Path]:
        """Get path to a result file.

        Args:
            filename: Name of the result file

        Returns:
            Path to file or None if not found
        """
        filepath = self.output_dir / filename
        if filepath.exists():
            return filepath
        return None

    def cleanup_upload(self, image_path: Path) -> None:
        """Clean up uploaded image after processing.

        Args:
            image_path: Path to the uploaded file
        """
        try:
            image_path.unlink()
        except OSError:
            pass
