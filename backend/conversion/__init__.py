"""Conversion module for pure Python document processing."""

from backend.conversion.base import ConversionError, ConversionResult
from backend.conversion.doc_handler import DocumentHandler
from backend.conversion.pdf_maker import PDFMaker
from backend.conversion.sheet_handler import SpreadsheetHandler
from backend.conversion.slide_handler import PresentationHandler

__all__ = [
    "ConversionResult",
    "ConversionError",
    "PDFMaker",
    "DocumentHandler",
    "SpreadsheetHandler",
    "PresentationHandler",
]
