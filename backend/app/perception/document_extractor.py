from pathlib import Path


class DocumentExtractionError(Exception):
    pass


def extract_pdf(file_path: Path) -> str:
    from pypdf import PdfReader

    reader = PdfReader(str(file_path))
    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            pages.append(f"[Page {page_number}]\n{text}")

    return "\n\n".join(pages)


def extract_docx(file_path: Path) -> str:
    from docx import Document

    document = Document(str(file_path))
    sections = []

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            sections.append(paragraph.text)

    for table_number, table in enumerate(document.tables, start=1):
        sections.append(f"\n[Table {table_number}]")

        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells]
            sections.append(" | ".join(cells))

    return "\n".join(sections)


def extract_pptx(file_path: Path) -> str:
    from pptx import Presentation

    presentation = Presentation(str(file_path))
    slides = []

    for slide_number, slide in enumerate(presentation.slides, start=1):
        slide_text = []

        for shape in slide.shapes:
            if getattr(shape, "has_text_frame", False):
                if shape.text.strip():
                    slide_text.append(shape.text)

            if getattr(shape, "has_table", False):
                for row in shape.table.rows:
                    cells = [cell.text.strip() for cell in row.cells]
                    slide_text.append(" | ".join(cells))

        if slide_text:
            slides.append(
                f"[Slide {slide_number}]\n" + "\n".join(slide_text)
            )

    return "\n\n".join(slides)


def extract_txt(file_path: Path) -> str:
    try:
        return file_path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        return file_path.read_text(encoding="cp1252")


def extract_document(file_path: str | Path) -> str:
    path = Path(file_path)

    if not path.exists() or not path.is_file():
        raise DocumentExtractionError(
            f"Document not found: {path}"
        )

    extension = path.suffix.lower()

    extractors = {
        ".pdf": extract_pdf,
        ".docx": extract_docx,
        ".pptx": extract_pptx,
        ".txt": extract_txt,
    }

    extractor = extractors.get(extension)

    if extractor is None:
        raise DocumentExtractionError(
            f"Unsupported document format: {extension}"
        )

    try:
        extracted_text = extractor(path)
    except Exception as exc:
        raise DocumentExtractionError(
            f"Could not extract text from {path.name}: {exc}"
        ) from exc

    if not extracted_text.strip():
        raise DocumentExtractionError(
            f"No readable text found in {path.name}. "
            "Scanned documents may require OCR."
        )

    return extracted_text
