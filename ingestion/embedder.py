"""
ingestion/embedder.py
---------------------
Wraps sentence-transformers into a LangChain-compatible embedding interface
and provides helpers for working with ChromaDB.
"""

from functools import lru_cache
from typing import List

from langchain_core.embeddings import Embeddings

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config


class SentenceTransformerEmbeddings(Embeddings):
    """
    LangChain-compatible wrapper around sentence-transformers.

    Uses the all-MiniLM-L6-v2 model by default (fast, good quality).
    The underlying model is loaded once and cached for the lifetime of the process.
    """

    def __init__(self, model_name: str = config.EMBEDDING_MODEL):
        """
        Initialise the embedding model.

        Args:
            model_name: HuggingFace model identifier.
        """
        from sentence_transformers import SentenceTransformer

        self.model_name = model_name
        self._model = SentenceTransformer(model_name)

    # ── LangChain interface ───────────────────────────────────────────────────

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """
        Embed a list of document strings.

        Args:
            texts: List of text strings to embed.

        Returns:
            List of embedding vectors (each a list of floats).
        """
        embeddings = self._model.encode(
            texts,
            batch_size=32,
            show_progress_bar=False,
            convert_to_numpy=True,
        )
        return embeddings.tolist()

    def embed_query(self, text: str) -> List[float]:
        """
        Embed a single query string.

        Args:
            text: The query string.

        Returns:
            Embedding vector as a list of floats.
        """
        embedding = self._model.encode(
            [text],
            show_progress_bar=False,
            convert_to_numpy=True,
        )
        return embedding[0].tolist()


@lru_cache(maxsize=1)
def get_embedder(model_name: str = config.EMBEDDING_MODEL) -> SentenceTransformerEmbeddings:
    """
    Return a cached singleton embedder instance.

    Using lru_cache ensures the model is loaded from disk only once,
    even if called from multiple modules.

    Args:
        model_name: HuggingFace model identifier.

    Returns:
        Cached SentenceTransformerEmbeddings instance.
    """
    return SentenceTransformerEmbeddings(model_name=model_name)
