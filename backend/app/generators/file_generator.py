from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from docx import Document
from openpyxl import Workbook
from pptx import Presentation

from app.config import settings
from app.storage.database import get_connection


class FileGenerator:

    def _save_record(self, file_id, filename, file_path, file_type):
        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO generated_files (
                    id, filename, file_path, file_type, created_at
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    file_id,
                    filename,
                    str(file_path),
                    file_type,
                    datetime.now(timezone.utc).isoformat(),
                ),
            )

    def _prepare_path(self, filename, extension):
        if not filename or Path(filename).name != filename:
            raise ValueError("Invalid output filename.")

        file_id = str(uuid4())
        safe_name = Path(filename).stem.strip()

        if not safe_name:
            raise ValueError("Filename cannot be empty.")

        safe_name = safe_name[:100]
        final_name = f"{safe_name}_{file_id[:8]}.{extension}"

        return file_id, final_name, settings.GENERATED_DIR / final_name

    def create_word(self, filename, title, paragraphs):
        file_id, final_name, path = self._prepare_path(
            filename, "docx"
        )

        document = Document()
        document.add_heading(title, level=0)

        for paragraph in paragraphs:
            document.add_paragraph(str(paragraph))

        document.save(path)

        self._save_record(
            file_id, final_name, path, "docx"
        )

        return {
            "file_id": file_id,
            "filename": final_name,
            "file_type": "docx",
        }

    def create_excel(self, filename, sheet_name, rows):
        file_id, final_name, path = self._prepare_path(
            filename, "xlsx"
        )

        workbook = Workbook()
        worksheet = workbook.active
        worksheet.title = sheet_name[:31] or "Sheet1"

        for row in rows:
            worksheet.append(row)

        workbook.save(path)

        self._save_record(
            file_id, final_name, path, "xlsx"
        )

        return {
            "file_id": file_id,
            "filename": final_name,
            "file_type": "xlsx",
        }

    def create_powerpoint(self, filename, slides):
        from pptx.dml.color import RGBColor
        from pptx.util import Inches, Pt
        from pptx.enum.text import PP_ALIGN
        from pptx.enum.shapes import MSO_SHAPE

        file_id, final_name, path = self._prepare_path(filename, "pptx")
        presentation = Presentation()
        presentation.slide_width = Inches(13.333)
        presentation.slide_height = Inches(7.5)

        navy = RGBColor(15, 28, 48)
        teal = RGBColor(0, 190, 170)
        white = RGBColor(245, 248, 252)
        muted = RGBColor(185, 202, 220)

        for index, data in enumerate(slides):
            slide = presentation.slides.add_slide(presentation.slide_layouts[6])
            slide.background.fill.solid()
            slide.background.fill.fore_color.rgb = navy

            bar = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.16), Inches(7.5)
            )
            bar.fill.solid()
            bar.fill.fore_color.rgb = teal
            bar.line.fill.background()

            title_box = slide.shapes.add_textbox(
                Inches(0.8), Inches(0.65), Inches(11.7), Inches(1.25)
            )
            title = title_box.text_frame
            title.word_wrap = True
            p = title.paragraphs[0]
            p.text = str(data.get("title", ""))
            p.font.name = "Aptos Display"
            p.font.size = Pt(34 if index else 40)
            p.font.bold = True
            p.font.color.rgb = white

            accent = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE,
                Inches(0.82), Inches(2.0), Inches(1.0), Inches(0.06)
            )
            accent.fill.solid()
            accent.fill.fore_color.rgb = teal
            accent.line.fill.background()

            content_box = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE,
                Inches(0.8), Inches(2.45), Inches(11.7), Inches(3.9)
            )
            content_box.fill.solid()
            content_box.fill.fore_color.rgb = RGBColor(25, 44, 67)
            content_box.line.fill.background()

            tf = content_box.text_frame
            tf.clear()
            tf.word_wrap = True
            tf.margin_left = Inches(0.4)
            tf.margin_right = Inches(0.35)
            tf.margin_top = Inches(0.3)

            content = str(data.get("content", ""))
            points = [x.strip(" •-\t") for x in content.splitlines() if x.strip()]
            if not points:
                points = [content]

            for point_index, point in enumerate(points[:7]):
                p = tf.paragraphs[0] if point_index == 0 else tf.add_paragraph()
                p.text = "•  " + point
                p.font.name = "Aptos"
                p.font.size = Pt(21)
                p.font.color.rgb = white
                p.space_after = Pt(18)

            footer = slide.shapes.add_textbox(
                Inches(0.85), Inches(6.85), Inches(11.5), Inches(0.3)
            )
            fp = footer.text_frame.paragraphs[0]
            fp.text = "SOVEREIGNAI  |  PRIVATE INTELLIGENCE"
            fp.font.size = Pt(10)
            fp.font.color.rgb = muted

            number = slide.shapes.add_textbox(
                Inches(12), Inches(6.85), Inches(0.5), Inches(0.3)
            )
            np = number.text_frame.paragraphs[0]
            np.text = str(index + 1)
            np.alignment = PP_ALIGN.RIGHT
            np.font.color.rgb = teal
            np.font.size = Pt(12)

        presentation.save(path)
        self._save_record(file_id, final_name, path, "pptx")

        return {
            "file_id": file_id,
            "filename": final_name,
            "file_type": "pptx",
        }

    def create_pdf(self, filename, title, paragraphs):
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_LEFT
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, PageBreak
        )

        file_id, final_name, path = self._prepare_path(filename, "pdf")

        document = SimpleDocTemplate(
            str(path),
            pagesize=A4,
            rightMargin=0.7 * inch,
            leftMargin=0.7 * inch,
            topMargin=0.7 * inch,
            bottomMargin=0.7 * inch,
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Title"],
            textColor=colors.HexColor("#0F1C30"),
            alignment=TA_LEFT,
            spaceAfter=20,
        )
        body_style = styles["BodyText"]
        body_style.leading = 16

        story = [Paragraph(str(title), title_style), Spacer(1, 12)]

        for paragraph in paragraphs:
            safe_text = (
                str(paragraph)
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
            )
            story.append(Paragraph(safe_text, body_style))
            story.append(Spacer(1, 10))

        document.build(story)
        self._save_record(file_id, final_name, path, "pdf")

        return {
            "file_id": file_id,
            "filename": final_name,
            "file_type": "pdf",
        }

    def create_text(self, filename, title, content):
        file_id, final_name, path = self._prepare_path(filename, "txt")

        with open(path, "w", encoding="utf-8") as output:
            output.write(str(title) + "\n\n")
            output.write(str(content))

        self._save_record(file_id, final_name, path, "txt")

        return {
            "file_id": file_id,
            "filename": final_name,
            "file_type": "txt",
        }


file_generator = FileGenerator()
