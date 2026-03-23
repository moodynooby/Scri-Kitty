"""PPT to PDF conversion backend service."""

import asyncio
import uuid
from pathlib import Path
from typing import Optional
from dataclasses import dataclass

from utils import safe_filename, allowed_file


# Constants
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500MB
ALLOWED_EXTENSIONS = {'ppt', 'pptx', 'doc', 'docx'}
PROCESS_TIMEOUT_SECONDS = 120


@dataclass
class UploadedFile:
    """Represents an uploaded file."""
    id: str
    name: str
    filename: str
    size: int
    path: Path


@dataclass
class ConversionResult:
    """Represents a conversion result."""
    name: str
    pdf_name: str
    success: bool
    error: Optional[str] = None


class PPTProcessor:
    """Handles PPT/Word to PDF conversion."""

    def __init__(self, upload_dir: Path, output_dir: Path):
        """Initialize the processor.

        Args:
            upload_dir: Directory for uploaded files
            output_dir: Directory for converted PDFs
        """
        self.upload_dir = upload_dir
        self.output_dir = output_dir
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

    async def save_file(self, filename: str, content: bytes) -> UploadedFile:
        """Save uploaded file with unique ID.

        Args:
            filename: Original filename
            content: File content as bytes

        Returns:
            UploadedFile with metadata
        """
        unique_id = str(uuid.uuid4())[:8]
        safe_name = safe_filename(filename)
        stored_filename = f"{unique_id}_{safe_name}"
        filepath = self.upload_dir / stored_filename

        filepath.write_bytes(content)

        return UploadedFile(
            id=unique_id,
            name=filename,
            filename=stored_filename,
            size=len(content),
            path=filepath,
        )

    async def convert_to_pdf(self, file: UploadedFile) -> ConversionResult:
        """Convert a single file to PDF using LibreOffice.

        Args:
            file: UploadedFile to convert

        Returns:
            ConversionResult with success status
        """
        if not file.path.exists():
            return ConversionResult(
                name=file.name,
                pdf_name="",
                success=False,
                error="File not found",
            )

        try:
            base_name = Path(file.filename).stem
            pdf_name = f"{base_name}.pdf"
            pdf_path = self.output_dir / pdf_name

            cmd = [
                'libreoffice',
                '--headless',
                '--norestore',
                '--convert-to', 'pdf',
                '--outdir', str(self.output_dir),
                str(file.path),
            ]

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
            except asyncio.TimeoutError:
                process.kill()
                await process.wait()
                return ConversionResult(
                    name=file.name,
                    pdf_name="",
                    success=False,
                    error=f"Conversion timeout ({PROCESS_TIMEOUT_SECONDS}s)",
                )

            if process.returncode == 0 and pdf_path.exists():
                return ConversionResult(
                    name=file.name,
                    pdf_name=pdf_name,
                    success=True,
                )
            else:
                error_msg = stderr.decode() if stderr else "Conversion failed"
                return ConversionResult(
                    name=file.name,
                    pdf_name="",
                    success=False,
                    error=error_msg,
                )

        except Exception as e:
            return ConversionResult(
                name=file.name,
                pdf_name="",
                success=False,
                error=str(e),
            )

        finally:
            # Clean up uploaded file
            try:
                file.path.unlink()
            except OSError:
                pass

    async def convert_files(self, files: list[UploadedFile]) -> list[ConversionResult]:
        """Convert multiple files to PDF.

        Args:
            files: List of UploadedFile objects

        Returns:
            List of ConversionResult objects
        """
        results = []
        for file in files:
            result = await self.convert_to_pdf(file)
            results.append(result)
        return results

    def get_available_pdfs(self) -> list[dict]:
        """Get list of available PDF files.

        Returns:
            List of file info dictionaries
        """
        files = []
        try:
            for filepath in self.output_dir.glob("*.pdf"):
                stat = filepath.stat()
                files.append({
                    'name': filepath.name,
                    'size': stat.st_size,
                    'modified': stat.st_mtime,
                })
        except OSError:
            pass
        return files

    def get_pdf_path(self, filename: str) -> Optional[Path]:
        """Get path to a PDF file.

        Args:
            filename: Name of the PDF file

        Returns:
            Path to file or None if not found
        """
        filepath = self.output_dir / filename
        if filepath.exists():
            return filepath
        return None
