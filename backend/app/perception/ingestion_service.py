from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.config import settings
from app.perception.file_validator import file_validator
from app.perception.document_extractor import extract_document
from app.perception.image_ocr import image_ocr
from app.storage.database import get_connection


class IngestionError(Exception):
    pass


class DocumentIngestionService:

    async def ingest(self, file: UploadFile):
        validated = await file_validator.validate(file)

        original_name = validated["filename"]
        extension = validated["extension"]
        content = validated["content"]

        document_id = str(uuid4())
        stored_filename = f"{document_id}{extension}"
        file_path = settings.UPLOAD_DIR / stored_filename

        try:
            file_path.write_bytes(content)

            if extension in image_ocr.SUPPORTED_FORMATS:
                extracted_text = image_ocr.extract_text(file_path)
            else:
                extracted_text = extract_document(file_path)

            if not extracted_text.strip():
                raise IngestionError(
                    "Document extraction produced no readable text."
                )

            now = datetime.now(timezone.utc).isoformat()

            with get_connection() as connection:
                connection.execute(
                    """
                    INSERT INTO documents (
                        id,
                        filename,
                        file_path,
                        file_type,
                        file_size,
                        status,
                        created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        document_id,
                        original_name,
                        str(file_path),
                        extension.lstrip("."),
                        len(content),
                        "processed",
                        now,
                    ),
                )

            return {
                "document_id": document_id,
                "filename": original_name,
                "file_type": extension,
                "file_size": len(content),
                "extracted_text": extracted_text,
                "status": "processed",
            }

        except Exception as exc:
            if file_path.exists():
                file_path.unlink()

            if isinstance(exc, IngestionError):
                raise

            raise IngestionError(
                f"Document ingestion failed: {exc}"
            ) from exc


ingestion_service = DocumentIngestionService()
