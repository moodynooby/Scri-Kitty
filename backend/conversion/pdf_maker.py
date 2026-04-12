"""PDF generation using xhtml2pdf and ReportLab."""

from pathlib import Path

from xhtml2pdf import pisa
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from backend.conversion.base import ConversionResult

STYLESHEET = """
body {
    font-family: Helvetica, sans-serif;
    font-size: 12pt;
    line-height: 1.5;
    margin: 1cm;
}
h1, h2, h3, h4, h5, h6 {
    color: #006A4E;
    margin-top: 1em;
    margin-bottom: 0.5em;
}
table {
    border-collapse: collapse;
    width: 100%;
    margin: 1em 0;
}
th, td {
    border: 1px solid #ddd;
    padding: 8px;
    text-align: left;
}
th {
    background-color: #006A4E;
    color: white;
}
img {
    max-width: 100%;
    height: auto;
}
code, pre {
    background-color: #f5f5f5;
    padding: 2px 5px;
    border-radius: 3px;
    font-family: monospace;
}
blockquote {
    border-left: 4px solid #006A4E;
    margin-left: 0;
    padding-left: 1em;
    color: #666;
}
"""


class PDFMaker:
    """Pure Python PDF generation using xhtml2pdf and ReportLab."""

    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def from_html(self, html: str, output_name: str) -> ConversionResult:
        """Generate PDF from HTML string using xhtml2pdf."""
        try:
            full_html = (
                f"<html><head><style>{STYLESHEET}</style></head>"
                f"<body>{html}</body></html>"
            )
            output_path = self.output_dir / output_name
            
            with open(output_path, "w+b") as f:
                pisa_status = pisa.CreatePDF(full_html, dest=f)
            
            if output_path.exists() and not pisa_status.err:
                return ConversionResult(
                    success=True,
                    output_path=output_path,
                    output_name=output_name,
                )
            elif output_path.exists() and pisa_status.err:
                return ConversionResult(
                    success=False,
                    error=f"PDF conversion errors occurred (error code: {pisa_status.err})",
                )
            return ConversionResult(
                success=False,
                error="PDF file was not created",
            )
        except Exception as e:
            return ConversionResult(success=False, error=str(e))

    def from_text(self, text: str, output_name: str) -> ConversionResult:
        """Generate PDF from plain text."""
        html = f"<pre>{text}</pre>"
        return self.from_html(html, output_name)

    def from_dataframe(
        self,
        data: list[list],
        headers: list[str],
        output_name: str,
        title: str = "",
    ) -> ConversionResult:
        """Generate PDF table from data using ReportLab."""
        try:
            output_path = self.output_dir / output_name

            doc = SimpleDocTemplate(
                str(output_path),
                pagesize=letter,
                rightMargin=30,
                leftMargin=30,
                topMargin=30,
                bottomMargin=30,
            )

            elements = []
            styles = getSampleStyleSheet()

            if title:
                elements.append(Paragraph(title, styles["Title"]))
                elements.append(Spacer(1, 12))

            table_data = [headers] + data
            table = Table(table_data)

            style = TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#006A4E")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 10),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                    ("BACKGROUND", (0, 1), (-1, -1), colors.white),
                    ("TEXTCOLOR", (0, 1), (-1, -1), colors.black),
                    ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                    ("FONTSIZE", (0, 1), (-1, -1), 9),
                    ("TOPPADDING", (0, 1), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 1), (-1, -1), 6),
                    ("GRID", (0, 0), (-1, -1), 1, colors.HexColor("#dddddd")),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ]
            )
            table.setStyle(style)
            elements.append(table)

            doc.build(elements)

            return ConversionResult(
                success=True,
                output_path=output_path,
                output_name=output_name,
            )
        except Exception as e:
            return ConversionResult(success=False, error=str(e))

    def from_image(self, image_path: Path, output_name: str) -> ConversionResult:
        """Generate PDF from image using ReportLab."""
        try:
            from PIL import Image

            output_path = self.output_dir / output_name

            img = Image.open(image_path)
            width, height = img.size

            page_width = 595
            page_height = 842
            margin = 50

            available_width = page_width - 2 * margin
            available_height = page_height - 2 * margin

            scale = min(available_width / width, available_height / height, 1.0)
            new_width = width * scale
            new_height = height * scale

            x = (page_width - new_width) / 2
            y = (page_height - new_height) / 2

            from reportlab.pdfgen import canvas

            c = canvas.Canvas(str(output_path), pagesize=letter)
            c.drawImage(str(image_path), x, y, width=new_width, height=new_height)
            c.save()

            return ConversionResult(
                success=True,
                output_path=output_path,
                output_name=output_name,
            )
        except Exception as e:
            return ConversionResult(success=False, error=str(e))

    def from_images(
        self, image_paths: list[Path], output_name: str
    ) -> ConversionResult:
        """Generate multi-page PDF from multiple images."""
        try:
            from PIL import Image

            output_path = self.output_dir / output_name

            from reportlab.pdfgen import canvas

            c = canvas.Canvas(str(output_path), pagesize=letter)

            for img_path in image_paths:
                img = Image.open(img_path)
                width, height = img.size

                page_width = 595
                page_height = 842

                scale = min(page_width / width, page_height / height)
                new_width = width * scale
                new_height = height * scale

                x = (page_width - new_width) / 2
                y = (page_height - new_height) / 2

                c.setPageSize(letter)
                c.drawImage(str(img_path), x, y, width=new_width, height=new_height)
                c.showPage()

            c.save()

            return ConversionResult(
                success=True,
                output_path=output_path,
                output_name=output_name,
            )
        except Exception as e:
            return ConversionResult(success=False, error=str(e))
