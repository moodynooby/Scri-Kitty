"""Document format handling (DOCX, RTF, TXT, HTML)."""

from pathlib import Path

import mammoth
from docx import Document

from backend.conversion.base import ConversionError, ConversionResult
from backend.conversion.pdf_maker import PDFMaker


class DocumentHandler:
    """Handles document format conversions."""

    def __init__(self, upload_dir: Path, output_dir: Path):
        self.upload_dir = upload_dir
        self.output_dir = output_dir
        self.pdf_maker = PDFMaker(output_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def read_file(self, file_path: Path) -> bytes:
        """Read file as bytes."""
        return file_path.read_bytes()

    def to_html(self, file_path: Path) -> tuple[str, list[str]]:
        """Convert document to HTML."""
        ext = file_path.suffix.lower().lstrip(".")

        if ext == "docx":
            return self._docx_to_html(file_path)
        elif ext in ("html", "htm", "xml"):
            return self._read_html(file_path)
        elif ext == "txt":
            return self._txt_to_html(file_path)
        else:
            raise ConversionError(f"Unsupported format: {ext}")

    def _docx_to_html(self, file_path: Path) -> tuple[str, list[str]]:
        """Convert DOCX to HTML using mammoth."""
        try:
            with open(file_path, "rb") as f:
                result = mammoth.convert_to_html(f)
                warnings = [msg.message for msg in result.messages]
                return result.value, warnings
        except Exception as e:
            raise ConversionError(f"DOCX conversion failed: {e}")

    def _read_html(self, file_path: Path) -> tuple[str, list[str]]:
        """Read HTML file."""
        try:
            content = file_path.read_text(encoding="utf-8")
            return content, []
        except Exception as e:
            raise ConversionError(f"HTML read failed: {e}")

    def _txt_to_html(self, file_path: Path) -> tuple[str, list[str]]:
        """Convert TXT to HTML."""
        try:
            content = file_path.read_text(encoding="utf-8")
            escaped = (
                content.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            )
            html = f"<pre>{escaped}</pre>"
            return html, []
        except Exception as e:
            raise ConversionError(f"TXT conversion failed: {e}")

    def to_pdf(self, file_path: Path, output_name: str) -> ConversionResult:
        """Convert document to PDF."""
        try:
            html, warnings = self.to_html(file_path)
            result = self.pdf_maker.from_html(html, output_name)
            result.warnings = warnings
            return result
        except ConversionError as e:
            return ConversionResult(success=False, error=str(e))

    def to_text(self, file_path: Path) -> str:
        """Extract text from document."""
        ext = file_path.suffix.lower().lstrip(".")

        if ext == "docx":
            return self._docx_to_text(file_path)
        elif ext in ("html", "htm", "xml", "txt"):
            return file_path.read_text(encoding="utf-8")
        else:
            raise ConversionError(f"Unsupported format for text extraction: {ext}")

    def _docx_to_text(self, file_path: Path) -> str:
        """Extract text from DOCX."""
        try:
            doc = Document(str(file_path))
            paragraphs = [p.text for p in doc.paragraphs]
            return "\n".join(paragraphs)
        except Exception as e:
            raise ConversionError(f"Text extraction failed: {e}")

    def to_docx(self, file_path: Path, output_name: str) -> ConversionResult:
        """Convert document to DOCX."""
        ext = file_path.suffix.lower().lstrip(".")

        try:
            if ext == "docx":
                return ConversionResult(
                    success=True,
                    output_path=file_path,
                    output_name=file_path.name,
                    warnings=["Same format - no conversion needed"],
                )
            else:
                raise ConversionError(f"Cannot convert {ext} to DOCX")
        except ConversionError as e:
            return ConversionResult(success=False, error=str(e))
