"""
Embedding generation using SentenceTransformers.
Singleton pattern to avoid reloading the model on every request.
"""
import logging
import numpy as np
from sentence_transformers import SentenceTransformer
from config import settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    _instance = None
    _model: SentenceTransformer = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def load(self):
        """Lazy-load the embedding model."""
        if self._model is None:
            logger.info(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
            self._model = SentenceTransformer(settings.EMBEDDING_MODEL)
            logger.info("Embedding model loaded.")

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        """Generate embeddings for a list of texts."""
        self.load()
        embeddings = self._model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
        return embeddings

    def embed_query(self, query: str) -> np.ndarray:
        """Generate embedding for a single query string."""
        self.load()
        return self._model.encode([query], convert_to_numpy=True)[0]

    @property
    def dimension(self) -> int:
        """Return embedding vector dimension."""
        self.load()
        return self._model.get_sentence_embedding_dimension()


# Module-level singleton
embedder = EmbeddingService()
