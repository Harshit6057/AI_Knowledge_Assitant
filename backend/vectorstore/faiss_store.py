"""
FAISS vector store for semantic search.
Persists index and metadata to disk.
"""
import json
import logging
import os
import numpy as np
import faiss

from config import settings
from embeddings.embedder import embedder

logger = logging.getLogger(__name__)

INDEX_FILE = os.path.join(settings.FAISS_INDEX_PATH, "index.faiss")
META_FILE = os.path.join(settings.FAISS_INDEX_PATH, "metadata.json")


class FAISSVectorStore:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._index = None
            cls._instance._metadata: list[dict] = []
        return cls._instance

    def _init_index(self):
        """Initialize a flat L2 FAISS index."""
        dim = embedder.dimension
        self._index = faiss.IndexFlatIP(dim)  # Inner Product (cosine if normalized)
        logger.info(f"Initialized new FAISS index with dimension {dim}.")

    def load(self):
        """Load persisted index and metadata from disk."""
        if os.path.exists(INDEX_FILE) and os.path.exists(META_FILE):
            self._index = faiss.read_index(INDEX_FILE)
            with open(META_FILE, "r", encoding="utf-8") as f:
                self._metadata = json.load(f)
            logger.info(f"Loaded FAISS index with {self._index.ntotal} vectors.")
        else:
            self._init_index()

    def save(self):
        """Persist index and metadata to disk."""
        os.makedirs(settings.FAISS_INDEX_PATH, exist_ok=True)
        faiss.write_index(self._index, INDEX_FILE)
        with open(META_FILE, "w", encoding="utf-8") as f:
            json.dump(self._metadata, f, ensure_ascii=False)
        logger.info("FAISS index saved.")

    def add_chunks(self, chunks: list[dict]):
        """
        Add text chunks with metadata to the vector store.
        Each chunk: {"text": str, "doc_id": int, "filename": str, "page": int, "chunk_index": int}
        """
        if self._index is None:
            self.load()

        texts = [c["text"] for c in chunks]
        embeddings = embedder.embed_texts(texts).astype("float32")

        # Normalize for cosine similarity via inner product
        faiss.normalize_L2(embeddings)

        self._index.add(embeddings)
        self._metadata.extend(chunks)
        self.save()
        logger.info(f"Added {len(chunks)} chunks to FAISS index.")

    def search(self, query: str, top_k: int = None) -> list[dict]:
        """
        Semantic search: returns top_k most relevant chunks with scores.
        """
        if self._index is None:
            self.load()

        if self._index.ntotal == 0:
            return []

        k = top_k or settings.TOP_K_RESULTS
        query_vec = embedder.embed_query(query).astype("float32").reshape(1, -1)
        faiss.normalize_L2(query_vec)

        scores, indices = self._index.search(query_vec, min(k, self._index.ntotal))

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue
            meta = self._metadata[idx].copy()
            meta["score"] = float(score)
            results.append(meta)

        return results

    def delete_by_doc_id(self, doc_id: int):
        """
        Remove all chunks belonging to a document.
        FAISS flat index doesn't support in-place deletion,
        so we rebuild the index without the deleted document.
        """
        if self._index is None:
            self.load()

        remaining = [m for m in self._metadata if m.get("doc_id") != doc_id]

        if not remaining:
            self._init_index()
            self._metadata = []
            self.save()
            return

        texts = [c["text"] for c in remaining]
        embeddings = embedder.embed_texts(texts).astype("float32")
        faiss.normalize_L2(embeddings)

        self._init_index()
        self._index.add(embeddings)
        self._metadata = remaining
        self.save()
        logger.info(f"Deleted doc_id={doc_id} from FAISS index. Remaining: {len(remaining)} chunks.")

    @property
    def total_vectors(self) -> int:
        if self._index is None:
            self.load()
        return self._index.ntotal


# Module-level singleton
vector_store = FAISSVectorStore()
