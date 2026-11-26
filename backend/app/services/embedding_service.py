"""
Embedding service using sentence-transformers.
"""

import numpy as np
from sentence_transformers import SentenceTransformer

from app.config import settings
from app.utils.logger import logger


class EmbeddingService:
    """Service for generating text embeddings."""

    def __init__(self):
        """Initialize embedding model."""
        logger.info(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
        self.model = SentenceTransformer(settings.EMBEDDING_MODEL)
        self.dimension = self.model.get_sentence_embedding_dimension()
        logger.info(f"Embedding model loaded. Dimension: {self.dimension}")

    def encode(self, texts: str | list[str]) -> np.ndarray:
        """
        Generate embeddings for text(s).

        Args:
            texts: Single text or list of texts

        Returns:
            Numpy array of embeddings
        """
        try:
            if isinstance(texts, str):
                texts = [texts]

            embeddings = self.model.encode(
                texts, convert_to_numpy=True, show_progress_bar=False
            )
            return embeddings
        except Exception as e:
            logger.error(f"Embedding generation error: {e}")
            raise

    def encode_single(self, text: str) -> list[float]:
        """
        Generate embedding for a single text.

        Args:
            text: Input text

        Returns:
            List of floats representing the embedding
        """
        embedding = self.encode(text)
        return embedding[0].tolist()

    def compute_similarity(
        self, embedding1: np.ndarray, embedding2: np.ndarray
    ) -> float:
        """
        Compute cosine similarity between two embeddings.

        Args:
            embedding1: First embedding
            embedding2: Second embedding

        Returns:
            Cosine similarity score (0-1)
        """
        try:
            # Normalize vectors
            norm1 = np.linalg.norm(embedding1)
            norm2 = np.linalg.norm(embedding2)

            if norm1 == 0 or norm2 == 0:
                return 0.0

            # Compute cosine similarity
            similarity = np.dot(embedding1, embedding2) / (norm1 * norm2)
            return float(similarity)
        except Exception as e:
            logger.error(f"Similarity computation error: {e}")
            return 0.0


# Export singleton instance
embedding_service = EmbeddingService()
