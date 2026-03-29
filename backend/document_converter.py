"""Universal Document Converter - Pure Python Backend."""

import os
import uuid
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from backend.conversion import (
    DocumentHandler,
    PDFMaker,
    PresentationHandler,
    SpreadsheetHandler,
)
from backend.conversion.base import ConversionResult

MAX_FILE_SIZE = int(os.environ.get("MAX_FILE_SIZE_MB", 50)) * 1024 * 1024
INPUT_FORMATS = {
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

OUTPUT_FORMATS = {
    "pdf": "PDF Document",
    "docx": "Microsoft Word",
    "odt": "OpenDocument Text",
    "html": "HTML Document",
    "txt": "Plain Text",
    "pptx": "Microsoft PowerPoint",
    "odp": "OpenDocument Presentation",
    "xlsx": "Microsoft Excel",
    "ods": "OpenDocument Spreadsheet",
    "csv": "CSV (Comma Separated)",
}

FORMAT_CATEGORIES = {
    "docx": "document",
    "doc": "document",
    "odt": "document",
    "rtf": "document",
    "txt": "document",
    "html": "document",
    "htm": "document",
    "xml": "document",
    "xls": "spreadsheet",
    "xlsx": "spreadsheet",
    "ods": "spreadsheet",
    "csv": "spreadsheet",
    "ppt": "presentation",
    "pptx": "presentation",
    "odp": "presentation",
    "pdf": "pdf",
}


@dataclass
class UploadedFile:
    id: str
    name: str
    filename: str
    size: int
    path: Path
    ext: str


class DocumentConverter:
    """Universal document converter using pure Python libraries."""

    def __init__(self, upload_dir: Path, output_dir: Path):
        self.upload_dir = upload_dir
        self.output_dir = output_dir
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.doc_handler = DocumentHandler(upload_dir, output_dir)
        self.sheet_handler = SpreadsheetHandler(upload_dir, output_dir)
        self.slide_handler = PresentationHandler(upload_dir, output_dir)
        self.pdf_maker = PDFMaker(output_dir)

    def get_format_category(self, ext: str) -> Optional[str]:
        return FORMAT_CATEGORIES.get(ext.lower())

    def validate_file(
        self, filename: str, content_size: int
    ) -> tuple[bool, Optional[str]]:
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

        if not ext or ext not in INPUT_FORMATS:
            supported = sorted(INPUT_FORMATS)
            return False, f"Unsupported file type. Supported: {', '.join(supported)}"

        if content_size > MAX_FILE_SIZE:
            return (
                False,
                f"File too large. Maximum size: {MAX_FILE_SIZE // 1024 // 1024}MB",
            )

        if content_size == 0:
            return False, "File is empty"

        return True, None

    def validate_conversion(
        self, input_ext: str, output_format: str
    ) -> tuple[bool, Optional[str]]:
        input_ext = input_ext.lower()
        output_format = output_format.lower()

        if input_ext not in INPUT_FORMATS:
            return False, f"Unsupported input format: .{input_ext}"

        if output_format not in OUTPUT_FORMATS:
            return False, f"Unsupported output format: .{output_format}"

        if input_ext == output_format:
            return False, f"File is already in .{output_format} format"

        return True, None

    def save_file(self, filename: str, content: bytes) -> UploadedFile:
        unique_id = str(uuid.uuid4())[:8]
        safe_name = self._safe_filename(filename)
        stored_filename = f"{unique_id}_{safe_name}"
        filepath = self.upload_dir / stored_filename

        filepath.write_bytes(content)
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

        return UploadedFile(
            id=unique_id,
            name=filename,
            filename=stored_filename,
            size=len(content),
            path=filepath,
            ext=ext,
        )

    def _safe_filename(self, filename: str) -> str:
        import re

        filename = re.sub(r"[^\w\s.-]", "", filename)
        return filename.replace(" ", "_")

    async def convert(self, file: UploadedFile, output_format: str) -> ConversionResult:
        if file.ext == "pdf" and output_format == "docx":
            return await self._pdf_to_docx(file)
        return self._convert_file(file.path, file.ext, output_format, file.name)

    def _convert_file(
        self, file_path: Path, input_ext: str, output_format: str, original_name: str
    ) -> ConversionResult:
        category = self.get_format_category(input_ext)
        base_name = file_path.stem
        output_name = f"{base_name}.{output_format}"

        if category == "document":
            return self._convert_document(file_path, output_format, output_name)
        elif category == "spreadsheet":
            return self._convert_spreadsheet(file_path, output_format, output_name)
        elif category == "presentation":
            return self._convert_presentation(file_path, output_format, output_name)
        elif input_ext == "pdf":
            return self._convert_pdf(file_path, output_format, output_name)
        else:
            return ConversionResult(
                success=False,
                error=f"Cannot convert .{input_ext} to .{output_format}",
            )

    def _convert_document(
        self, file_path: Path, output_format: str, output_name: str
    ) -> ConversionResult:
        if output_format == "pdf":
            return self.doc_handler.to_pdf(file_path, output_name)
        elif output_format == "html":
            html, warnings = self.doc_handler.to_html(file_path)
            html_path = self.output_dir / output_name.replace(".html", ".htm")
            html_path.write_text(html)
            result = ConversionResult(
                success=True,
                output_path=html_path,
                output_name=html_path.name,
                warnings=warnings,
            )
            result.output_name = html_path.name
            return result
        elif output_format == "txt":
            text = self.doc_handler.to_text(file_path)
            txt_path = self.output_dir / output_name
            txt_path.write_text(text)
            return ConversionResult(
                success=True,
                output_path=txt_path,
                output_name=output_name,
            )
        elif output_format == "docx":
            return self.doc_handler.to_docx(file_path, output_name)
        elif output_format == "odt":
            return self.doc_handler.to_odt(file_path, output_name)
        else:
            return ConversionResult(
                success=False,
                error=f"Cannot convert document to .{output_format}",
            )

    def _convert_spreadsheet(
        self, file_path: Path, output_format: str, output_name: str
    ) -> ConversionResult:
        if output_format == "pdf":
            return self.sheet_handler.to_pdf(file_path, output_name)
        elif output_format == "html":
            html = self.sheet_handler.to_html(file_path)
            html_path = self.output_dir / output_name.replace(".html", ".htm")
            html_path.write_text(html)
            return ConversionResult(
                success=True,
                output_path=html_path,
                output_name=html_path.name,
            )
        elif output_format == "txt":
            text = self.sheet_handler.to_text(file_path)
            txt_path = self.output_dir / output_name.replace(output_format, "txt")
            txt_path.write_text(text)
            return ConversionResult(
                success=True,
                output_path=txt_path,
                output_name=txt_path.name,
            )
        elif output_format == "xlsx":
            return self.sheet_handler.to_xlsx(file_path, output_name)
        elif output_format == "ods":
            return self.sheet_handler.to_ods(file_path, output_name)
        elif output_format == "csv":
            return self.sheet_handler.to_csv(file_path, output_name)
        else:
            return ConversionResult(
                success=False,
                error=f"Cannot convert spreadsheet to .{output_format}",
            )

    def _convert_presentation(
        self, file_path: Path, output_format: str, output_name: str
    ) -> ConversionResult:
        if output_format == "pdf":
            return self.slide_handler.to_pdf(file_path, output_name)
        elif output_format == "html":
            html = self.slide_handler.to_html(file_path)
            html_path = self.output_dir / output_name.replace(".html", ".htm")
            html_path.write_text(html)
            return ConversionResult(
                success=True,
                output_path=html_path,
                output_name=html_path.name,
            )
        elif output_format == "txt":
            text = self.slide_handler.to_text(file_path)
            txt_path = self.output_dir / output_name.replace(output_format, "txt")
            txt_path.write_text(text)
            return ConversionResult(
                success=True,
                output_path=txt_path,
                output_name=txt_path.name,
            )
        elif output_format == "pptx":
            return self.slide_handler.to_pptx(file_path, output_name)
        elif output_format == "odp":
            return self.slide_handler.to_odp(file_path, output_name)
        else:
            return ConversionResult(
                success=False,
                error=f"Cannot convert presentation to .{output_format}",
            )

    def _convert_pdf(
        self, file_path: Path, output_format: str, output_name: str
    ) -> ConversionResult:
        if output_format == "html":
            return ConversionResult(
                success=False,
                error="PDF to HTML conversion is not supported yet",
            )
        elif output_format == "txt":
            return ConversionResult(
                success=False,
                error="PDF to text conversion is not supported yet",
            )
        else:
            return ConversionResult(
                success=False,
                error=f"Cannot convert PDF to .{output_format}",
            )

    async def _pdf_to_docx(self, file: UploadedFile) -> ConversionResult:
        try:
            from pdf2docx import Converter

            base_name = Path(file.filename).stem
            output_name = f"{base_name}.docx"
            output_path = self.output_dir / output_name

            cv = Converter(str(file.path))
            cv.convert(str(output_path))
            cv.close()

            if output_path.exists():
                return ConversionResult(
                    success=True,
                    output_path=output_path,
                    output_name=output_name,
                )
            return ConversionResult(
                success=False,
                error="Conversion failed - no output file created",
            )
        except Exception as e:
            return ConversionResult(success=False, error=str(e))
        finally:
            try:
                file.path.unlink()
            except OSError:
                pass

    def get_output_path(self, filename: str) -> Optional[Path]:
        filepath = self.output_dir / filename
        if filepath.exists():
            return filepath
        return None

    def create_zip(self, files: list[str], zip_path: str) -> bool:
        try:
            zip_filepath = self.output_dir / zip_path
            with zipfile.ZipFile(zip_filepath, "w", zipfile.ZIP_DEFLATED) as zf:
                for filename in files:
                    filepath = self.output_dir / filename
                    if filepath.exists():
                        zf.write(filepath, filename)
            return True
        except Exception:
            return False

    def cleanup_old_files(self, max_age_seconds: int = 3600) -> int:
        import time

        current_time = time.time()
        deleted = 0

        for directory in [self.upload_dir, self.output_dir]:
            if not directory.exists():
                continue
            for filepath in directory.iterdir():
                if filepath.is_file():
                    try:
                        if current_time - filepath.stat().st_mtime > max_age_seconds:
                            filepath.unlink()
                            deleted += 1
                    except OSError:
                        pass

        return deleted
