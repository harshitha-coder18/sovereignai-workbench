import numpy as np

from app.config import settings


class EmbeddingEngine:

    def __init__(self):
        self.model = None
        self.model_name = settings.EMBEDDING_MODEL
        self.device = "cpu"

    def _load_model(self):
        if self.model is None:
            print("Loading local embedding model...")

            from sentence_transformers import SentenceTransformer

            self.model = SentenceTransformer(
                self.model_name,
                device=self.device,
            )

            print("Embedding model loaded successfully.")

        return self.model

    def embed_documents(self, texts, batch_size=32):
        if not texts:
            return np.empty((0, 0), dtype=np.float32)

        model = self._load_model()

        embeddings = model.encode(
            texts,
            batch_size=batch_size,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )

        return np.asarray(embeddings, dtype=np.float32)

    def embed_query(self, query):
        model = self._load_model()

        embedding = model.encode(
            [query],
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )

        return np.asarray(embedding[0], dtype=np.float32)

    def get_embedding_dimension(self):
        model = self._load_model()
        return model.get_embedding_dimension()


embedding_engine = EmbeddingEngine()

