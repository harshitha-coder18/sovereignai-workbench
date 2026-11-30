from pathlib import Path

from app.config import settings
from app.rag.rag_engine import rag_engine
from app.storage.database import get_connection


class DocumentManager:

    def _get_safe_file_path(self, stored_path):
        upload_dir = settings.UPLOAD_DIR.resolve()
        file_path = Path(stored_path).resolve()

        if not file_path.is_relative_to(upload_dir):
            raise ValueError(
                "Document path is outside the upload directory."
            )

        return file_path

    def list_documents(self):
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT id, filename, file_type, file_size,
                       status, created_at
                FROM documents
                ORDER BY created_at DESC
                """
            ).fetchall()

        return [dict(row) for row in rows]

    def get_document(self, document_id):
        with get_connection() as connection:
            row = connection.execute(
                """
                SELECT *
                FROM documents
                WHERE id = ?
                """,
                (document_id,),
            ).fetchone()

        return dict(row) if row else None

    def delete_document(self, document_id):
        document = self.get_document(document_id)

        if not document:
            return {
                "success": False,
                "message": "Document not found.",
            }

        file_path = self._get_safe_file_path(
            document["file_path"]
        )

        # Remove vectors first. A failure prevents DB deletion.
        rag_engine.delete_document(document_id)

        # Delete the permanent database record.
        with get_connection() as connection:
            connection.execute(
                "DELETE FROM documents WHERE id = ?",
                (document_id,),
            )

        # Delete the physical file last.
        if file_path.exists():
            file_path.unlink()

        return {
            "success": True,
            "document_id": document_id,
            "filename": document["filename"],
            "message": "Document deleted successfully.",
        }


document_manager = DocumentManager()
