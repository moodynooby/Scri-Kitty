"""OCR processor for scanned PDFs."""

import io
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image


@dataclass
class OCRResult:
    """Result of OCR processing."""

    success: bool
    text: str = ""
    error: str = ""
    page_count: int = 0


@dataclass
class ImageOCRResult:
    """Result of OCR on images in a document."""

    success: bool
    image_count: int = 0
    texts: list[str] = field(default_factory=list)
    error: str = ""


class OCRProcessor:
    """Handles OCR for scanned PDFs and images in documents."""

    def __init__(self):
        self._engine = None

    @property
    def engine(self):
        """Lazy-load OCR engine."""
        if self._engine is None:
            from rapidocr_onnxruntime import RapidOCR

            self._engine = RapidOCR()
        return self._engine

    def check_pdf_text(self, pdf_path: Path) -> tuple[bool, int]:
        """Check if PDF appears to be scanned and return word count."""
        if not pdf_path.exists():
            return True, 0
        try:
            import pdfplumber

            with pdfplumber.open(pdf_path) as pdf:
                total_text = ""

                for page in pdf.pages:
                    text = page.extract_text() or ""
                    total_text += text + " "

                word_count = len(total_text.split())
                is_scanned = word_count < 50

                return is_scanned, word_count
        except Exception:
            return True, 0

    def extract_text(self, pdf_path: Path) -> OCRResult:
        """Extract text from PDF using OCR."""
        if not pdf_path.exists():
            return OCRResult(success=False, error=f"File not found: {pdf_path}")
        try:
            from pdf2image import convert_from_path

            pages = convert_from_path(str(pdf_path), dpi=200)
            all_text = []
            total_pages = len(pages)

            for i, page in enumerate(pages):
                img_array = np.array(page)
                result, _ = self.engine(img_array)

                if result:
                    page_text = "\n".join([line[1] for line in result])
                    all_text.append(f"--- Page {i + 1} ---\n{page_text}")

            return OCRResult(
                success=True,
                text="\n\n".join(all_text),
                page_count=total_pages,
            )
        except Exception as e:
            return OCRResult(success=False, error=str(e))

    def extract_text_from_image(self, image_path: Path) -> OCRResult:
        """Extract text from a single image using OCR."""
        try:
            img = Image.open(image_path)
            img_array = np.array(img)

            result, _ = self.engine(img_array)

            if result:
                text = "\n".join([line[1] for line in result])
                return OCRResult(success=True, text=text)
            else:
                return OCRResult(success=True, text="No text detected in image")
        except Exception as e:
            return OCRResult(success=False, error=str(e))

    def extract_images_from_docx(self, docx_path: Path) -> list[tuple[str, bytes]]:
        """Extract images from a DOCX file.

        Returns list of (image_name, image_bytes) tuples.
        """
        images = []
        try:
            with zipfile.ZipFile(docx_path, "r") as zf:
                for name in zf.namelist():
                    if name.startswith("word/media/"):
                        img_data = zf.read(name)
                        img_name = Path(name).name
                        images.append((img_name, img_data))
        except Exception:
            pass
        return images

    def ocr_docx_images(self, docx_path: Path) -> ImageOCRResult:
        """OCR all images in a DOCX file and return extracted texts."""
        images = self.extract_images_from_docx(docx_path)

        if not images:
            return ImageOCRResult(success=True, image_count=0)

        all_texts = []
        for img_name, img_data in images:
            try:
                img = Image.open(io.BytesIO(img_data))
                img_array = np.array(img)
                result, _ = self.engine(img_array)

                if result:
                    text = "\n".join([line[1] for line in result])
                    all_texts.append(f"[Image: {img_name}]\n{text}")
            except Exception:
                continue

        return ImageOCRResult(
            success=True,
            image_count=len(images),
            texts=all_texts,
        )
