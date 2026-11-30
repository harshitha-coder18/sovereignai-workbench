from typing import Any


class CitationFormatter:

    def format_sources(self, sources: list[dict[str, Any]]):
        citations = []

        for index, source in enumerate(sources, start=1):
            metadata = source.get("metadata", {})

            filename = (
                source.get("filename")
                or metadata.get("filename")
                or "Unknown document"
            )

            document_id = (
                source.get("document_id")
                or metadata.get("document_id")
            )

            chunk_id = (
                source.get("chunk_id")
                or metadata.get("chunk_id")
            )

            score = source.get("score")

            citations.append({
                "citation_number": index,
                "label": f"[{index}]",
                "document_id": document_id,
                "filename": filename,
                "chunk_id": chunk_id,
                "similarity_score": (
                    round(float(score), 4)
                    if score is not None
                    else None
                ),
                "excerpt": self._make_excerpt(
                    source.get("text", "")
                ),
            })

        return citations

    @staticmethod
    def _make_excerpt(text: str, limit: int = 350):
        cleaned = " ".join(str(text).split())

        if len(cleaned) <= limit:
            return cleaned

        return cleaned[:limit].rsplit(" ", 1)[0] + "..."


citation_formatter = CitationFormatter()
