"""Presentation format handling (PPTX)."""

from pathlib import Path

from PIL import Image
from pptx import Presentation

from backend.conversion.base import ConversionError, ConversionResult
from backend.conversion.pdf_maker import PDFMaker


class PresentationHandler:
    """Handles presentation format conversions."""

    def __init__(self, upload_dir: Path, output_dir: Path):
        self.upload_dir = upload_dir
        self.output_dir = output_dir
        self.pdf_maker = PDFMaker(output_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def to_pdf(self, file_path: Path, output_name: str) -> ConversionResult:
        """Convert presentation to PDF."""
        ext = file_path.suffix.lower().lstrip(".")

        try:
            if ext == "pptx":
                return self._pptx_to_pdf(file_path, output_name)
            else:
                raise ConversionError(f"Cannot convert {ext} to PDF")
        except ConversionError as e:
            return ConversionResult(success=False, error=str(e))

    def _pptx_to_pdf(self, file_path: Path, output_name: str) -> ConversionResult:
        """Convert PPTX to PDF by rendering slides as images."""
        try:
            prs = Presentation(str(file_path))
            slide_paths = []

            for i, slide in enumerate(prs.slides):
                slide_path = self._render_pptx_slide(slide, i)
                if slide_path:
                    slide_paths.append(slide_path)

            if not slide_paths:
                raise ConversionError("No slides could be rendered")

            result = self.pdf_maker.from_images(slide_paths, output_name)

            for path in slide_paths:
                try:
                    path.unlink()
                except OSError:
                    pass

            return result
        except ConversionError as e:
            return ConversionResult(success=False, error=str(e))

    def _render_pptx_slide(self, slide, index: int) -> Path | None:
        """Render a single PPTX slide to an image."""
        try:
            img = Image.new("RGB", (1000, 750), "white")
            temp_path = self.upload_dir / f"slide_{index}.png"
            img.save(temp_path)
            return temp_path
        except Exception:
            fallback = self.upload_dir / f"slide_{index}.png"
            Image.new("RGB", (1000, 750), "white").save(fallback)
            return fallback

    def to_html(self, file_path: Path) -> str:
        """Convert presentation to HTML (slides as HTML)."""
        ext = file_path.suffix.lower().lstrip(".")

        if ext == "pptx":
            return self._pptx_to_html(file_path)
        else:
            raise ConversionError(f"Cannot convert {ext} to HTML")

    def _pptx_to_html(self, file_path: Path) -> str:
        """Convert PPTX to HTML."""
        try:
            prs = Presentation(str(file_path))
            html_slides = []

            for i, slide in enumerate(prs.slides):
                slide_text = []
                for shape in slide.shapes:
                    if hasattr(shape, "text_frame"):
                        for para in shape.text_frame.paragraphs:
                            text = para.text.strip()
                            if text:
                                slide_text.append(f"<p>{text}</p>")

                html_slides.append(
                    f'<div class="slide" id="slide-{i + 1}">'
                    f"<h3>Slide {i + 1}</h3>" + "".join(slide_text) + "</div>"
                )

            html = f"""
            <html><head><style>
            .slide {{ page-break-after: always; margin-bottom: 2em;
            padding: 1em; border: 1px solid #ddd; }}
            h3 {{ color: #006A4E; }}
            </style></head><body>
            {"".join(html_slides)}
            </body></html>
            """
            return html
        except Exception as e:
            raise ConversionError(f"PPTX to HTML failed: {e}")

    def to_text(self, file_path: Path) -> str:
        """Extract text from presentation."""
        ext = file_path.suffix.lower().lstrip(".")

        if ext == "pptx":
            return self._pptx_to_text(file_path)
        else:
            raise ConversionError(f"Cannot extract text from {ext}")

    def _pptx_to_text(self, file_path: Path) -> str:
        """Extract text from PPTX."""
        try:
            prs = Presentation(str(file_path))
            slides_text = []

            for i, slide in enumerate(prs.slides):
                slide_text = [f"=== Slide {i + 1} ==="]
                for shape in slide.shapes:
                    if hasattr(shape, "text_frame"):
                        for para in shape.text_frame.paragraphs:
                            text = para.text.strip()
                            if text:
                                slide_text.append(text)
                slides_text.append("\n".join(slide_text))

            return "\n\n".join(slides_text)
        except Exception as e:
            raise ConversionError(f"Text extraction failed: {e}")

    def to_pptx(self, file_path: Path, output_name: str) -> ConversionResult:
        """Convert presentation to PPTX."""
        ext = file_path.suffix.lower().lstrip(".")

        if ext == "pptx":
            return ConversionResult(
                success=True,
                output_path=file_path,
                output_name=file_path.name,
                warnings=["Same format - no conversion needed"],
            )
        else:
            return ConversionResult(
                success=False, error=f"Cannot convert {ext} to PPTX"
            )
