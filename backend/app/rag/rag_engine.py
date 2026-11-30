from app.rag.chunking import text_chunker
from app.rag.embeddings import embedding_engine
from app.rag.vector_store import vector_store


class RAGEngine:

    def index_document(self, document_id, filename, text):
        if not document_id:
            raise ValueError("Document ID is required.")

        if not text or not text.strip():
            raise ValueError("Document text cannot be empty.")

        chunks = text_chunker.create_chunks(
            text=text,
            document_id=document_id,
            filename=filename,
        )

        if not chunks:
            raise ValueError("No chunks were generated.")

        chunk_texts = [chunk["text"] for chunk in chunks]

        embeddings = embedding_engine.embed_documents(chunk_texts)

        if len(embeddings) != len(chunks):
            raise RuntimeError(
                "Embedding count does not match generated chunk count."
            )

        vector_ids = vector_store.add_documents(
            chunks=chunks,
            embeddings=embeddings,
        )

        if len(vector_ids) != len(chunks):
            raise RuntimeError(
                "Indexed vector count does not match generated chunk count."
            )

        return {
            "document_id": document_id,
            "filename": filename,
            "total_chunks": len(chunks),
            "indexed_vectors": len(vector_ids),
            "status": "indexed",
        }

    def retrieve(self, query, top_k=5, min_score=None, document_id=None):
        if not query or not query.strip():
            raise ValueError("Search query cannot be empty.")

        if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k <= 0:
            raise ValueError("top_k must be a positive integer.")

        if min_score is not None:
            if not isinstance(min_score, (int, float)) or not -1 <= min_score <= 1:
                raise ValueError("min_score must be between -1 and 1.")

        query_embedding = embedding_engine.embed_query(query)

        results = vector_store.search(
            query_embedding=query_embedding,
            top_k=top_k,
            document_id=document_id,
        )

        if min_score is not None:
            results = [
                result for result in results
                if result["score"] >= min_score
            ]

        passages = []

        for result in results:
            metadata = result["metadata"]
            text = metadata.get("text", "")

            if not text:
                continue

            passages.append({
                "text": text,
                "document_id": metadata.get("document_id"),
                "filename": metadata.get("filename"),
                "chunk_id": metadata.get("chunk_id"),
                "chunk_index": metadata.get("chunk_index"),
                "similarity_score": result["score"],
                "vector_id": result["vector_id"],
            })

        return passages

    def build_context(self, passages):
        context_parts = []

        for index, passage in enumerate(passages, start=1):
            filename = passage.get("filename") or "Unknown document"
            chunk_index = passage.get("chunk_index")

            context_parts.append(
                f"[Source {index}: {filename}, "
                f"Chunk {chunk_index}]\n"
                f"{passage['text']}"
            )

        return "\n\n".join(context_parts)

    def delete_document(self, document_id):
        if not document_id:
            raise ValueError("Document ID is required.")

        return vector_store.delete_document(document_id)

    def get_statistics(self):
        return vector_store.get_statistics()


rag_engine = RAGEngine()

