from app.rag.rag_engine import rag_engine


class DocumentSearchService:

    def search(
        self,
        query: str,
        top_k: int = 5,
        min_score: float | None = None,
    ):
        if not query or not query.strip():
            raise ValueError("Search query cannot be empty.")

        if not 1 <= top_k <= 20:
            raise ValueError("top_k must be between 1 and 20.")

        if min_score is not None and not -1 <= min_score <= 1:
            raise ValueError("min_score must be between -1 and 1.")

        results = rag_engine.retrieve(
            query=query.strip(),
            top_k=top_k,
            min_score=min_score,
        )

        return {
            "query": query,
            "total_results": len(results),
            "results": [
                {
                    "document_id": item.get("document_id"),
                    "filename": item.get("filename"),
                    "chunk_id": item.get("chunk_id"),
                    "text": item.get("text"),
                    "similarity_score": item.get("similarity_score"),
                }
                for item in results
            ],
        }


document_search_service = DocumentSearchService()

