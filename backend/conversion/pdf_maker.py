"""PDF generation using ReportLab."""

import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
)

from backend.conversion.base import ConversionResult


class PDFMaker:
    """Pure Python PDF generation using ReportLab."""

    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def from_html(self, html: str, output_name: str) -> ConversionResult:
        """Generate PDF from HTML string using ReportLab."""
        try:
            output_path = self.output_dir / output_name

            doc = SimpleDocTemplate(
                str(output_path),
                pagesize=letter,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=72,
            )

            styles = getSampleStyleSheet()
            elements = []

            # Parse HTML and convert to reportlab elements
            elements = self._html_to_elements(html, styles)

            doc.build(elements)

            if output_path.exists():
                return ConversionResult(
                    success=True,
                    output_path=output_path,
                    output_name=output_name,
                )
            return ConversionResult(
                success=False,
                error="PDF file was not created",
            )
        except Exception as e:
            return ConversionResult(success=False, error=str(e))

    def _html_to_elements(self, html: str, styles):
        """Convert HTML string to ReportLab elements."""
        elements = []

        # Remove HTML tags we can't handle and normalize
        html = html.replace("\n", " ").replace("\r", " ")

        # Split by block-level elements
        blocks = re.split(r'(<h[1-6][^>]*>.*?</h[1-6]>|<p[^>]*>.*?</p>|<table[^>]*>.*?</table>|<br\s*/?>)', html, flags=re.IGNORECASE | re.DOTALL)

        for block in blocks:
            if not block or not block.strip():
                continue

            block = block.strip()

            # Handle headings
            heading_match = re.match(r'<h([1-6])[^>]*>(.*?)</h\1>', block, re.IGNORECASE | re.DOTALL)
            if heading_match:
                level = int(heading_match.group(1))
                text = self._clean_html(heading_match.group(2))
                style_name = f'Heading{min(level, 6)}'
                style = styles[style_name]
                elements.append(Paragraph(text, style))
                elements.append(Spacer(1, 6))
                continue

            # Handle paragraphs
            para_match = re.match(r'<p[^>]*>(.*?)</p>', block, re.IGNORECASE | re.DOTALL)
            if para_match:
                text = self._clean_html(para_match.group(1))
                if text.strip():
                    elements.append(Paragraph(text, styles['Normal']))
                    elements.append(Spacer(1, 6))
                continue

            # Handle line breaks
            if re.match(r'<br\s*/?>', block, re.IGNORECASE):
                elements.append(Spacer(1, 6))
                continue

            # Handle tables
            table_match = re.match(r'<table[^>]*>(.*?)</table>', block, re.IGNORECASE | re.DOTALL)
            if table_match:
                table_elements = self._parse_html_table(table_match.group(1), styles)
                elements.extend(table_elements)
                elements.append(Spacer(1, 12))
                continue

            # Handle preformatted text
            pre_match = re.match(r'<pre[^>]*>(.*?)</pre>', block, re.IGNORECASE | re.DOTALL)
            if pre_match:
                text = pre_match.group(1)
                elements.append(Paragraph(text, styles['Code']))
                elements.append(Spacer(1, 6))
                continue

            # Handle blockquotes
            quote_match = re.match(r'<blockquote[^>]*>(.*?)</blockquote>', block, re.IGNORECASE | re.DOTALL)
            if quote_match:
                text = self._clean_html(quote_match.group(1))
                style = styles['Normal']
                elements.append(Paragraph(f'<i>"{text}"</i>', style))
                elements.append(Spacer(1, 6))
                continue

            # Handle standalone headings without paragraphs
            heading_match = re.match(r'<h([1-6])[^>]*>(.*?)</h\1>', block, re.IGNORECASE | re.DOTALL)
            if heading_match:
                level = int(heading_match.group(1))
                text = self._clean_html(heading_match.group(2))
                style_name = f'Heading{min(level, 6)}'
                style = styles[style_name]
                elements.append(Paragraph(text, style))
                elements.append(Spacer(1, 6))
                continue

            # Handle text with inline formatting
            text = self._clean_html(block)
            if text.strip():
                elements.append(Paragraph(text, styles['Normal']))
                elements.append(Spacer(1, 6))

        return elements

    def _clean_html(self, html: str) -> str:
        """Clean HTML and convert to ReportLab-compatible markup."""
        # Remove script and style tags
        html = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.IGNORECASE | re.DOTALL)
        html = re.sub(r'<style[^>]*>.*?</style>', '', html,flags=re.IGNORECASE | re.DOTALL)

        # Convert common HTML tags to ReportLab markup
        html = re.sub(r'<strong[^>]*>(.*?)</strong>', r'<b>\1</b>', html,flags=re.IGNORECASE | re.DOTALL)
        html = re.sub(r'<b[^>]*>(.*?)</b>', r'<b>\1</b>', html, flags=re.IGNORECASE | re.DOTALL)
        html = re.sub(r'<em[^>]*>(.*?)</em>', r'<i>\1</i>', html,flags=re.IGNORECASE | re.DOTALL)
        html = re.sub(r'<i[^>]*>(.*?)</i>', r'<i>\1</i>', html, flags=re.IGNORECASE | re.DOTALL)
        html = re.sub(r'<u[^>]*>(.*?)</u>', r'<u>\1</u>', html,flags=re.IGNORECASE | re.DOTALL)
        html = re.sub(r'<code[^>]*>(.*?)</code>', r'<font face="Courier">\1</font>', html, flags=re.IGNORECASE | re.DOTALL)
        html = re.sub(r'<br\s*/?>', '<br/>', html, flags=re.IGNORECASE)
        html = re.sub(r'<a[^>]*>(.*?)</a>', r'\1', html, flags=re.IGNORECASE | re.DOTALL)

        # Remove remaining tags
        html = re.sub(r'<[^>]+>', '', html)

        # Unescape common entities
        html = html.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').replace('&nbsp;', ' ')
        html = html.replace('&quot;', '"').replace('&#39;', "'")

        return html.strip()

    def _parse_html_table(self, table_html: str, styles):
        """Parse HTML table into ReportLab table elements."""
        rows = re.findall(r'<tr[^>]*>(.*?)</tr>', table_html, re.IGNORECASE | re.DOTALL)

        if not rows:
            return [Paragraph("No table data", styles['Normal'])]

        table_data = []
        is_header_row = True

        for row in rows:
            cells = re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', row, re.IGNORECASE | re.DOTALL)
            row_data = [self._clean_html(cell) for cell in cells]
            table_data.append(row_data)

        if len(table_data) == 0:
            return [Paragraph("Empty table", styles['Normal'])]

        # Create the table
        table = Table(table_data)

        # Style the table
        style_commands = [
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor("#dddddd")),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#006A4E")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('TOPPADDING', (0, 1), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]

        table.setStyle(TableStyle(style_commands))

        return [KeepTogether([table])]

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
