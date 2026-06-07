"""
LexGuard Embedder Service
Handles clause embedding using sentence-transformers all-MiniLM-L6-v2.
Includes LRU cache for performance optimization.
"""

import hashlib
import functools
from typing import Optional

from sentence_transformers import SentenceTransformer


class ClauseEmbedder:
    """
    Embeds legal clauses using sentence-transformers all-MiniLM-L6-v2.
    Produces 384-dimensional vectors optimized for semantic similarity.
    Includes LRU cache to avoid re-embedding identical clauses.
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self._model: Optional[SentenceTransformer] = None
        self._cache: dict[str, list[float]] = {}
        self._cache_hits = 0
        self._cache_misses = 0
        self._max_cache_size = 512

    @property
    def model(self) -> SentenceTransformer:
        """Lazy-load the model on first access."""
        if self._model is None:
            self._model = SentenceTransformer(self.model_name)
        return self._model

    def _get_cache_key(self, text: str) -> str:
        """Generate SHA-256 hash key for caching."""
        return hashlib.sha256(text.encode('utf-8')).hexdigest()

    def embed_single(self, text: str) -> list[float]:
        """
        Embed a single clause text. Uses LRU cache for duplicate clauses.
        Returns 384-dimensional float vector.
        """
        cache_key = self._get_cache_key(text)

        if cache_key in self._cache:
            self._cache_hits += 1
            return self._cache[cache_key]

        self._cache_misses += 1
        embedding = self.model.encode([text], show_progress_bar=False)[0]
        result = embedding.tolist()

        # LRU eviction if cache is full
        if len(self._cache) >= self._max_cache_size:
            # Remove oldest entry (first key)
            oldest_key = next(iter(self._cache))
            del self._cache[oldest_key]

        self._cache[cache_key] = result
        return result

    def embed_batch(self, clauses: list[str], batch_size: int = 32) -> list[list[float]]:
        """
        Embed a batch of clause texts efficiently.
        Uses batch encoding for better GPU utilization and caches results.

        Args:
            clauses: List of clause text strings
            batch_size: Batch size for encoding

        Returns:
            List of 384-dimensional float vectors
        """
        results = []
        uncached_indices = []
        uncached_texts = []

        # Check cache for each clause
        for i, text in enumerate(clauses):
            cache_key = self._get_cache_key(text)
            if cache_key in self._cache:
                self._cache_hits += 1
                results.append(self._cache[cache_key])
            else:
                self._cache_misses += 1
                results.append(None)  # Placeholder
                uncached_indices.append(i)
                uncached_texts.append(text)

        # Batch encode uncached clauses
        if uncached_texts:
            embeddings = self.model.encode(
                uncached_texts,
                batch_size=batch_size,
                show_progress_bar=False
            )

            for idx, embedding in zip(uncached_indices, embeddings):
                result = embedding.tolist()
                results[idx] = result

                # Cache the result
                cache_key = self._get_cache_key(uncached_texts[uncached_indices.index(idx)])
                if len(self._cache) < self._max_cache_size:
                    self._cache[cache_key] = result

        return results

    def get_cache_stats(self) -> dict[str, int]:
        """Return cache hit/miss statistics."""
        return {
            "cache_hits": self._cache_hits,
            "cache_misses": self._cache_misses,
            "cache_size": len(self._cache),
        }

    def clear_cache(self):
        """Clear the embedding cache."""
        self._cache.clear()
        self._cache_hits = 0
        self._cache_misses = 0

# Global instance
_embedder_instance = None

def is_model_loaded() -> bool:
    """Check if the embedding model has been loaded."""
    global _embedder_instance
    return _embedder_instance is not None and _embedder_instance._model is not None

def get_embedder():
    """Get or create the global embedder instance."""
    global _embedder_instance
    if _embedder_instance is None:
        _embedder_instance = ClauseEmbedder()
    return _embedder_instance