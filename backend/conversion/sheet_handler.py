"""Spreadsheet format handling (XLSX, CSV)."""

from pathlib import Path

import pandas as pd

from backend.conversion.base import ConversionError, ConversionResult
from backend.conversion.pdf_maker import PDFMaker


class SpreadsheetHandler:
    """Handles spreadsheet format conversions."""

    def __init__(self, upload_dir: Path, output_dir: Path):
        self.upload_dir = upload_dir
        self.output_dir = output_dir
        self.pdf_maker = PDFMaker(output_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def read_file(self, file_path: Path) -> pd.DataFrame:
        """Read spreadsheet file into DataFrame."""
        ext = file_path.suffix.lower().lstrip(".")

        if ext == "csv":
            return pd.read_csv(file_path)
        elif ext in ("xlsx", "xls"):
            return pd.read_excel(file_path)
        else:
            raise ConversionError(f"Unsupported format: {ext}")

    def to_pdf(
        self, file_path: Path, output_name: str, title: str = ""
    ) -> ConversionResult:
        """Convert spreadsheet to PDF."""
        try:
            ext = file_path.suffix.lower().lstrip(".")

            if ext == "csv":
                return self._csv_to_pdf(file_path, output_name, title)
            elif ext in ("xlsx", "xls"):
                return self._excel_to_pdf(file_path, output_name, title)
            else:
                raise ConversionError(f"Cannot convert {ext} to PDF")
        except ConversionError as e:
            return ConversionResult(success=False, error=str(e))

    def _csv_to_pdf(
        self, file_path: Path, output_name: str, title: str
    ) -> ConversionResult:
        """Convert CSV to PDF."""
        try:
            df = pd.read_csv(file_path)
            return self._dataframe_to_pdf(df, output_name, title or file_path.stem)
        except Exception as e:
            return ConversionResult(success=False, error=f"CSV to PDF failed: {e}")

    def _excel_to_pdf(
        self, file_path: Path, output_name: str, title: str
    ) -> ConversionResult:
        """Convert Excel to PDF."""
        try:
            df = pd.read_excel(file_path)
            return self._dataframe_to_pdf(df, output_name, title or file_path.stem)
        except Exception as e:
            return ConversionResult(success=False, error=f"Excel to PDF failed: {e}")

    def _dataframe_to_pdf(
        self, df: pd.DataFrame, output_name: str, title: str
    ) -> ConversionResult:
        """Convert DataFrame to PDF table."""
        headers = list(df.columns)
        data = df.fillna("").astype(str).values.tolist()
        max_rows = 100
        if len(data) > max_rows:
            data = data[:max_rows]
            warnings = [f"Showing first {max_rows} rows of {len(df)} total rows"]
        else:
            warnings = []
        result = self.pdf_maker.from_dataframe(data, headers, output_name, title)
        result.warnings = warnings
        return result

    def to_text(self, file_path: Path) -> str:
        """Extract text from spreadsheet."""
        try:
            df = self.read_file(file_path)
            return df.to_string(index=False)
        except Exception as e:
            raise ConversionError(f"Text extraction failed: {e}")

    def to_html(self, file_path: Path) -> str:
        """Convert spreadsheet to HTML table."""
        try:
            df = self.read_file(file_path)
            return df.to_html(index=False, border=1, classes="data-table")
        except Exception as e:
            raise ConversionError(f"HTML conversion failed: {e}")

    def to_xlsx(self, file_path: Path, output_name: str) -> ConversionResult:
        """Convert spreadsheet to XLSX."""
        ext = file_path.suffix.lower().lstrip(".")

        try:
            if ext == "xlsx":
                return ConversionResult(
                    success=True,
                    output_path=file_path,
                    output_name=file_path.name,
                    warnings=["Same format - no conversion needed"],
                )
            elif ext == "csv":
                return self._csv_to_xlsx(file_path, output_name)
            else:
                raise ConversionError(f"Cannot convert {ext} to XLSX")
        except ConversionError as e:
            return ConversionResult(success=False, error=str(e))

    def _csv_to_xlsx(self, file_path: Path, output_name: str) -> ConversionResult:
        """Convert CSV to XLSX."""
        try:
            df = pd.read_csv(file_path)
            output_path = self.output_dir / output_name
            df.to_excel(output_path, index=False, engine="openpyxl")
            return ConversionResult(
                success=True,
                output_path=output_path,
                output_name=output_name,
            )
        except Exception as e:
            return ConversionResult(success=False, error=str(e))

    def to_csv(self, file_path: Path, output_name: str) -> ConversionResult:
        """Convert spreadsheet to CSV."""
        ext = file_path.suffix.lower().lstrip(".")

        try:
            if ext == "csv":
                return ConversionResult(
                    success=True,
                    output_path=file_path,
                    output_name=file_path.name,
                    warnings=["Same format - no conversion needed"],
                )
            else:
                df = self.read_file(file_path)
                output_path = self.output_dir / output_name
                df.to_csv(output_path, index=False)
                return ConversionResult(
                    success=True,
                    output_path=output_path,
                    output_name=output_name,
                )
        except ConversionError as e:
            return ConversionResult(success=False, error=str(e))
