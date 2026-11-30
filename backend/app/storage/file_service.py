from pathlib import Path

from app.config import settings
from app.storage.database import get_connection


class FileService:

    def get_uploaded_file(self, document_id: str):
        with get_connection() as connection:
            row = connection.execute(
                """
                SELECT id, filename, file_path, file_type
                FROM documents
                WHERE id = ?
                """,
                (document_id,),
            ).fetchone()

        if row is None:
            return None

        stored_path = Path(row["file_path"])

        if not stored_path.is_absolute():
            stored_path = settings.UPLOAD_DIR / stored_path

        resolved_path = stored_path.resolve()
        upload_root = settings.UPLOAD_DIR.resolve()

        if not resolved_path.is_relative_to(upload_root):
            raise PermissionError(
                "File access outside upload storage is forbidden."
            )

        if not resolved_path.is_file():
            return None

        return {
            "document_id": row["id"],
            "filename": Path(row["filename"]).name,
            "file_type": row["file_type"],
            "path": resolved_path,
        }

    def get_generated_file(self, file_id: str):
        with get_connection() as connection:
            row = connection.execute(
                """
                SELECT id, filename, file_path, file_type
                FROM generated_files
                WHERE id = ?
                """,
                (file_id,),
            ).fetchone()

        if row is None:
            return None

        stored_path = Path(row["file_path"])

        if not stored_path.is_absolute():
            stored_path = settings.GENERATED_DIR / stored_path

        resolved_path = stored_path.resolve()
        generated_root = settings.GENERATED_DIR.resolve()

        if not resolved_path.is_relative_to(generated_root):
            raise PermissionError(
                "File access outside generated storage is forbidden."
            )

        if not resolved_path.is_file():
            return None

        return {
            "file_id": row["id"],
            "filename": Path(row["filename"]).name,
            "file_type": row["file_type"],
            "path": resolved_path,
        }


file_service = FileService()
