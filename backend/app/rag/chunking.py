import re
from uuid import uuid4


class TextChunker:
    def __init__(
        self,
        chunk_size=1000,
        chunk_overlap=200,
        min_chunk_size=50,
    ):
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")

        if chunk_overlap < 0 or chunk_overlap >= chunk_size:
            raise ValueError(
                "chunk_overlap must be non-negative and smaller than chunk_size"
            )

        if min_chunk_size < 0 or min_chunk_size > chunk_size:
            raise ValueError(
                "min_chunk_size must be between 0 and chunk_size"
            )

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.min_chunk_size = min_chunk_size

    def clean_text(self, text):
        if not isinstance(text, str):
            raise TypeError("Text must be a string")

        text = text.replace("\x00", "")
        text = text.replace("\r\n", "\n")
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)

        return text.strip()

    def split_text(self, text):
        text = self.clean_text(text)

        if not text:
            return []

        chunks = []
        start = 0
        text_length = len(text)

        while start < text_length:
            end = min(start + self.chunk_size, text_length)

            if end < text_length:
                boundary = text.rfind("\n", start, end)

                if boundary == -1 or boundary <= start + self.chunk_size // 2:
                    boundary = text.rfind(" ", start, end)

                if boundary > start:
                    end = boundary

            chunk = text[start:end].strip()

            if chunk and (
                len(chunk) >= self.min_chunk_size or not chunks
            ):
                chunks.append({
                    "chunk_id": str(uuid4()),
                    "text": chunk,
                    "start_index": start,
                    "end_index": end,
                })

            if end >= text_length:
                break

            next_start = max(start + 1, end - self.chunk_overlap)

            while next_start < end and text[next_start].isspace():
                next_start += 1

            start = next_start

        return chunks

    def create_chunks(self, text, document_id=None, filename=None):
        chunks = self.split_text(text)

        for index, chunk in enumerate(chunks):
            chunk["chunk_index"] = index
            chunk["document_id"] = document_id
            chunk["filename"] = filename

        return chunks


text_chunker = TextChunker()
