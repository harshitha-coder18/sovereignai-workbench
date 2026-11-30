from pathlib import Path

from fastapi import UploadFile

from app.perception.secure_ingestion import secure_ingestion_service
from app.rag.document_indexer import (
    document_indexing_service,
)
from app.storage.database import get_connection


class DocumentProcessingError(Exception):
    pass


class DocumentProcessingCoordinator:

    def _rollback_document(self, document_id):
        if not document_id:
            return

        # Remove any partially created vector entries.
        try:
            document_indexing_service.remove_document(document_id)
        except Exception as exc:
            print(f"Vector cleanup warning: {exc}")

        # Find and remove the permanent document record.
        file_path = None

        try:
            with get_connection() as connection:
                row = connection.execute(
                    "SELECT file_path FROM documents WHERE id = ?",
                    (document_id,),
                ).fetchone()

                if row:
                    file_path = row["file_path"]

                connection.execute(
                    "DELETE FROM documents WHERE id = ?",
                    (document_id,),
                )
        except Exception as exc:
            print(f"Database cleanup warning: {exc}")

        # Remove the uploaded physical file.
        if file_path:
            try:
                path = Path(file_path)

                if path.exists():
                    path.unlink()
            except OSError as exc:
                print(f"File cleanup warning: {exc}")

    async def process_upload(self, file: UploadFile):
        document = None

        try:
            # Step 1: Securely validate, store and extract.
            document = await secure_ingestion_service.ingest(file)

            document_id = document["document_id"]
            filename = document["filename"]
            extracted_text = document["extracted_text"]

            # Step 2: Generate embeddings and index chunks.
            indexing_result = (
                document_indexing_service.index_document(
                    document_id=document_id,
                    filename=filename,
                    extracted_text=extracted_text,
                )
            )

            # Step 3: Confirm successful indexing in SQLite.
            with get_connection() as connection:
                cursor = connection.execute(
                    """
                    UPDATE documents
                    SET status = ?
                    WHERE id = ?
                    """,
                    ("indexed", document_id),
                )

                if cursor.rowcount != 1:
                    raise DocumentProcessingError(
                        "Document record could not be updated."
                    )

            return {
                "document_id": document_id,
                "filename": filename,
                "file_type": document.get("file_type"),
                "file_size": document.get("file_size"),
                "status": "indexed",
                "chunk_count": indexing_result["chunk_count"],
                "indexed_vectors": indexing_result.get(
                    "indexed_vectors", 0
                ),
                "message": "Document uploaded and indexed successfully.",
            }

        except Exception as exc:
            if document and document.get("document_id"):
                self._rollback_document(
                    document["document_id"]
                )

            if isinstance(exc, DocumentProcessingError):
                raise

            raise DocumentProcessingError(
                f"Document processing failed: {exc}"
            ) from exc


document_processing_coordinator = DocumentProcessingCoordinator()
