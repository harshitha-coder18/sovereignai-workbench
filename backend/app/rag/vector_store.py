import json
import threading
import uuid
from pathlib import Path

import faiss
import numpy as np

from app.config import settings


class VectorStoreError(Exception):
    pass


class FAISSVectorStore:

    def __init__(self):
        self.storage_dir = settings.DATA_DIR / "vector_store"
        self.storage_dir.mkdir(parents=True, exist_ok=True)

        self.index_path = self.storage_dir / "documents.faiss"
        self.metadata_path = self.storage_dir / "metadata.json"
        self.manifest_path = self.storage_dir / "manifest.json"

        self.index = None
        self.metadata = {}
        self.next_id = 0
        self.generation = None
        self.lock = threading.RLock()

        self._load()

    def _load(self):
        with self.lock:
            try:
                if self.manifest_path.exists():
                    with open(
                        self.manifest_path,
                        "r",
                        encoding="utf-8",
                    ) as file:
                        manifest = json.load(file)

                    generation = manifest["generation"]

                    index_path = self.storage_dir / (
                        manifest["index_file"]
                    )
                    metadata_path = self.storage_dir / (
                        manifest["metadata_file"]
                    )

                    if not index_path.exists() or not metadata_path.exists():
                        raise VectorStoreError(
                            "The active vector-store generation is incomplete."
                        )

                    self.index = faiss.read_index(str(index_path))

                    with open(
                        metadata_path,
                        "r",
                        encoding="utf-8",
                    ) as file:
                        data = json.load(file)

                    self.metadata = data["metadata"]
                    self.next_id = int(data["next_id"])
                    self.generation = generation

                elif self.index_path.exists() and self.metadata_path.exists():
                    # Support migration from the previous storage format.
                    self.index = faiss.read_index(str(self.index_path))

                    with open(
                        self.metadata_path,
                        "r",
                        encoding="utf-8",
                    ) as file:
                        data = json.load(file)

                    self.metadata = data.get("metadata", {})
                    self.next_id = int(data.get("next_id", 0))

                elif self.index_path.exists() or self.metadata_path.exists():
                    raise VectorStoreError(
                        "Legacy vector database files are incomplete."
                    )

                if self.index is not None:
                    if self.index.ntotal != len(self.metadata):
                        raise VectorStoreError(
                            "FAISS index and metadata counts do not match."
                        )

            except Exception as exc:
                raise VectorStoreError(
                    f"Could not load vector database: {exc}"
                ) from exc

    def _save(self):
        if self.index is None:
            return

        generation = uuid.uuid4().hex

        index_filename = f"documents.{generation}.faiss"
        metadata_filename = f"metadata.{generation}.json"

        index_path = self.storage_dir / index_filename
        metadata_path = self.storage_dir / metadata_filename

        manifest_temp = self.storage_dir / "manifest.tmp.json"

        try:
            faiss.write_index(self.index, str(index_path))

            with open(
                metadata_path,
                "w",
                encoding="utf-8",
            ) as file:
                json.dump(
                    {
                        "next_id": self.next_id,
                        "metadata": self.metadata,
                    },
                    file,
                    ensure_ascii=False,
                    indent=2,
                )
                file.flush()

            manifest = {
                "generation": generation,
                "index_file": index_filename,
                "metadata_file": metadata_filename,
            }

            with open(
                manifest_temp,
                "w",
                encoding="utf-8",
            ) as file:
                json.dump(manifest, file, indent=2)
                file.flush()

            # The manifest is the atomic commit point.
            manifest_temp.replace(self.manifest_path)

            self.generation = generation

        except Exception as exc:
            for path in (
                index_path,
                metadata_path,
                manifest_temp,
            ):
                try:
                    if path.exists():
                        path.unlink()
                except OSError:
                    pass

            raise VectorStoreError(
                f"Could not persist vector database: {exc}"
            ) from exc

    def add_documents(self, chunks, embeddings):
        if not chunks:
            return []

        vectors = np.asarray(embeddings, dtype="float32")

        if vectors.ndim != 2:
            raise ValueError("Embeddings must be a 2D array.")

        if len(chunks) != len(vectors):
            raise ValueError(
                "Number of chunks and embeddings must match."
            )

        if not np.isfinite(vectors).all():
            raise ValueError("Embeddings contain invalid values.")

        norms = np.linalg.norm(vectors, axis=1, keepdims=True)

        if np.any(norms == 0):
            raise ValueError("Zero-length embeddings are not supported.")

        vectors = np.ascontiguousarray(
            vectors / norms,
            dtype="float32",
        )

        with self.lock:
            dimension = vectors.shape[1]

            old_index = (
                faiss.clone_index(self.index)
                if self.index is not None
                else None
            )
            old_metadata = dict(self.metadata)
            old_next_id = self.next_id

            try:
                if self.index is None:
                    self.index = faiss.IndexIDMap2(
                        faiss.IndexFlatIP(dimension)
                    )

                if dimension != self.index.d:
                    raise ValueError(
                        f"Embedding dimension mismatch: expected "
                        f"{self.index.d}, received {dimension}."
                    )

                assigned_ids = list(
                    range(self.next_id, self.next_id + len(chunks))
                )

                ids = np.asarray(assigned_ids, dtype="int64")

                self.index.add_with_ids(vectors, ids)

                for vector_id, chunk in zip(assigned_ids, chunks):
                    self.metadata[str(vector_id)] = dict(chunk)

                self.next_id += len(chunks)

                self._save()

                return assigned_ids

            except Exception:
                self.index = old_index
                self.metadata = old_metadata
                self.next_id = old_next_id
                raise

    
    def search(self, query_embedding, top_k=5, document_id=None):
        if top_k <= 0:
            raise ValueError("top_k must be positive.")

        vector = np.asarray(
            query_embedding,
            dtype="float32",
        ).reshape(1, -1)

        if not np.isfinite(vector).all():
            raise ValueError("Query embedding contains invalid values.")

        norm = np.linalg.norm(vector)

        if norm == 0:
            raise ValueError("Query embedding cannot be zero.")

        vector = np.ascontiguousarray(
            vector / norm,
            dtype="float32",
        )

        with self.lock:
            if self.index is None or self.index.ntotal == 0:
                return []

            if vector.shape[1] != self.index.d:
                raise ValueError(
                    f"Query dimension mismatch: expected "
                    f"{self.index.d}, received {vector.shape[1]}."
                )

            search_k = (
                self.index.ntotal
                if document_id is not None
                else min(top_k, self.index.ntotal)
            )

            scores, ids = self.index.search(
                vector,
                search_k,
            )

            results = []

            for score, vector_id in zip(scores[0], ids[0]):
                if vector_id == -1:
                    continue

                item = self.metadata.get(str(int(vector_id)))

                if item is None:
                    continue

                if document_id is not None and item.get("document_id") != document_id:
                    continue

                results.append({
                    "vector_id": int(vector_id),
                    "score": float(score),
                    "metadata": item,
                })

            return results

    def delete_document(self, document_id):
        with self.lock:
            if self.index is None:
                return 0

            matching_ids = [
                int(vector_id)
                for vector_id, item in self.metadata.items()
                if item.get("document_id") == document_id
            ]

            if not matching_ids:
                return 0

            old_index = faiss.clone_index(self.index)
            old_metadata = dict(self.metadata)

            try:
                ids = np.asarray(matching_ids, dtype="int64")

                self.index.remove_ids(ids)

                for vector_id in matching_ids:
                    self.metadata.pop(str(vector_id), None)

                self._save()

                return len(matching_ids)

            except Exception:
                self.index = old_index
                self.metadata = old_metadata
                raise

    def get_statistics(self):
        with self.lock:
            return {
                "total_vectors": (
                    self.index.ntotal if self.index is not None else 0
                ),
                "embedding_dimension": (
                    self.index.d if self.index is not None else None
                ),
                "storage_directory": str(self.storage_dir),
                "generation": self.generation,
            }


vector_store = FAISSVectorStore()





