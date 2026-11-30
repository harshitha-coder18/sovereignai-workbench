from app.rag.rag_engine import rag_engine


class DocumentIndexingError(Exception):
    pass


class DocumentIndexingService:

    def index_document(
        self,
        document_id: str,
        filename: str,
        extracted_text: str,
    ):
        if not document_id:
            raise DocumentIndexingError("Document ID is required.")

        if not filename:
            raise DocumentIndexingError("Document filename is required.")

        if not extracted_text or not extracted_text.strip():
            raise DocumentIndexingError(
                "Document contains no indexable text."
            )

        try:
            result = rag_engine.index_document(
                document_id=document_id,
                filename=filename,
                text=extracted_text,
            )

            chunk_count = result.get("total_chunks", 0)
            indexed_vectors = result.get("indexed_vectors", 0)

            if chunk_count <= 0 or indexed_vectors != chunk_count:
                raise DocumentIndexingError(
                    "Indexing was incomplete. Chunk and vector counts do not match."
                )

            return {
                "document_id": document_id,
                "filename": filename,
                "status": "indexed",
                "chunk_count": chunk_count,
                "indexed_vectors": indexed_vectors,
                "message": "Document successfully indexed.",
            }

        except Exception as exc:
            raise DocumentIndexingError(
                f"Document indexing failed: {exc}"
            ) from exc

    def remove_document(self, document_id: str):
        if not document_id:
            raise DocumentIndexingError("Document ID is required.")

        try:
            return rag_engine.delete_document(document_id)

        except Exception as exc:
            raise DocumentIndexingError(
                f"Could not remove document from vector storage: {exc}"
            ) from exc


document_indexing_service = DocumentIndexingService()
