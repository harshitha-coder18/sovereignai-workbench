from pathlib import Path

from app.perception.document_extractor import (
    extract_document,
    DocumentExtractionError,
)
from app.storage.file_service import file_service


class FilePreviewError(Exception):
    pass


class FilePreviewService:

    def preview(self, document_id: str, max_characters: int = 3000):
        if not 100 <= max_characters <= 10000:
            raise FilePreviewError(
                "Preview length must be between 100 and 10000 characters."
            )

        file_info = file_service.get_uploaded_file(document_id)

        if file_info is None:
            raise FilePreviewError("Document not found.")

        extension = Path(file_info["filename"]).suffix.lower()

        if extension not in {".pdf", ".docx", ".pptx", ".txt"}:
            raise FilePreviewError(
                "Text preview is not supported for this file type."
            )

        try:
            extracted_text = extract_document(
                file_info["path"]
            )
        except DocumentExtractionError as exc:
            raise FilePreviewError(
                f"Could not preview document: {exc}"
            ) from exc

        preview_text = extracted_text[:max_characters]

        return {
            "document_id": document_id,
            "filename": file_info["filename"],
            "file_type": extension.lstrip("."),
            "preview": preview_text,
            "total_characters": len(extracted_text),
            "preview_characters": len(preview_text),
            "truncated": len(extracted_text) > max_characters,
        }


file_preview_service = FilePreviewService()
