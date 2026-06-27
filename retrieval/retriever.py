"""
retrieval/retriever.py
----------------------
Queries ChromaDB for the most relevant document chunks given a user query.
Completely decoupled from the ingestion and generation modules.
"""

from typing import List, Tuple
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config
from ingestion.embedder import get_embedder


# ── Internal helpers ──────────────────────────────────────────────────────────

def _get_collection():
    """
    Open the existing ChromaDB collection (read-only perspective).

    Returns:
        chromadb.Collection instance.

    Raises:
        RuntimeError: If the collection does not exist / has no data.
    """
    import chromadb
    from chromadb.config import Settings

    client = chromadb.PersistentClient(
        path=config.CHROMA_PATH,
        settings=Settings(anonymized_telemetry=False),
    )
    collection = client.get_or_create_collection(
        name=config.COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )
    return collection


# ── Public API ────────────────────────────────────────────────────────────────

def retrieve(
    query: str,
    top_k: int = config.TOP_K,
    source_filter: str | None = None,
) -> List[dict]:
    """
    Retrieve the top-k most relevant chunks for a query.

    Args:
        query:         Natural language query string.
        top_k:         Number of results to return.
        source_filter: If provided, restrict results to this source filename.

    Returns:
        List of dicts, each containing:
            - text       (str)  : The chunk text.
            - metadata   (dict) : Page number, source file, chunk index, etc.
            - distance   (float): Cosine distance (lower = more similar).
            - score      (float): Similarity score = 1 - distance.
    """
    if not query.strip():
        return []

    embedder   = get_embedder()
    collection = _get_collection()

    if collection.count() == 0:
        return []

    query_embedding = embedder.embed_query(query)

    where_filter = {"source_file": source_filter} if source_filter else None

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"],
        where=where_filter,
    )

    chunks = []
    for text, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        chunks.append(
            {
                "text": text,
                "metadata": meta,
                "distance": round(dist, 4),
                "score": round(1.0 - dist, 4),
            }
        )
    
    # ========================= DEBUG =========================
    print("\n" + "=" * 100)
    print(f"QUERY : {query}")
    print(f"Retrieved {len(chunks)} chunks\n")

    for i, chunk in enumerate(chunks, 1):
        print(f"Rank {i}")
        print(f"Score : {chunk['score']}")
        print(f"Distance : {chunk['distance']}")
        print(f"Page : {chunk['metadata'].get('page', '?')}")
        print(f"Source : {chunk['metadata'].get('source_file', 'Unknown')}")
        print("-" * 80)
        print(f"Chunk Length : {len(chunk['text'])} characters")
        print(chunk["text"])
        print("-" * 80)

    print("=" * 100 + "\n")
    # =========================================================

    return chunks


def retrieve_with_scores(
    query: str,
    top_k: int = config.TOP_K,
) -> List[Tuple[str, float]]:
    """
    Simplified retrieval returning (text, score) tuples.

    Args:
        query: Natural language query.
        top_k: Number of results.

    Returns:
        List of (chunk_text, similarity_score) tuples sorted by score descending.
    """
    results = retrieve(query, top_k=top_k)
    return [(r["text"], r["score"]) for r in results]


def format_context(chunks: List[dict]) -> str:
    """
    Format retrieved chunks into a single context string for the LLM prompt.

    Args:
        chunks: List of chunk dicts as returned by retrieve().

    Returns:
        Formatted multi-chunk context string.
    """
    if not chunks:
        return "No relevant context found."

    parts = []
    for i, chunk in enumerate(chunks, 1):
        source = chunk["metadata"].get("source_file", "unknown")
        page   = chunk["metadata"].get("page", "?")
        parts.append(
            f"[Chunk {i} | Source: {source} | Page: {page}]\n{chunk['text']}"
        )

    return "\n\n---\n\n".join(parts)
