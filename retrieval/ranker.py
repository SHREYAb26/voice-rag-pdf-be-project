"""
retrieval/ranker.py
-------------------
Optional post-retrieval reranking utilities.

Provides simple heuristic reranking (keyword boost) and a stub for
cross-encoder reranking if a heavier model is available.
"""

from typing import List
import re


def keyword_boost_rerank(
    query: str,
    chunks: List[dict],
    boost_weight: float = 0.15,
) -> List[dict]:
    """
    Rerank chunks by boosting their score when they contain query keywords.

    This is a lightweight, dependency-free heuristic that improves precision
    for short, keyword-heavy queries without needing a second model.

    Algorithm:
      final_score = cosine_score + boost_weight * (keyword_hits / total_keywords)

    Args:
        query:        The user query string.
        chunks:       List of chunk dicts (must have 'text' and 'score' keys).
        boost_weight: Maximum additive boost (default 0.15).

    Returns:
        Re-sorted list of chunk dicts with updated 'score' and added 'rerank_score'.
    """
    if not chunks:
        return chunks

    # Normalise query into individual keyword tokens
    keywords = [w.lower() for w in re.findall(r"\b\w{3,}\b", query)]
    if not keywords:
        return chunks

    reranked = []
    for chunk in chunks:
        text_lower = chunk["text"].lower()
        hits = sum(1 for kw in keywords if kw in text_lower)
        keyword_ratio = hits / len(keywords)
        boosted_score = chunk["score"] + boost_weight * keyword_ratio
        reranked.append({**chunk, "rerank_score": round(boosted_score, 4)})

    reranked.sort(key=lambda c: c["rerank_score"], reverse=True)
    return reranked


def deduplicate_chunks(chunks: List[dict], similarity_threshold: float = 0.95) -> List[dict]:
    """
    Remove near-duplicate chunks that share a very high text overlap.

    Uses simple character-level Jaccard similarity on word sets.

    Args:
        chunks:               List of chunk dicts.
        similarity_threshold: Chunks with Jaccard similarity above this are deduplicated.

    Returns:
        Deduplicated list of chunk dicts.
    """
    if len(chunks) <= 1:
        return chunks

    def word_set(text: str):
        return set(re.findall(r"\b\w+\b", text.lower()))

    def jaccard(a: set, b: set) -> float:
        if not a and not b:
            return 1.0
        return len(a & b) / len(a | b)

    kept = [chunks[0]]
    for candidate in chunks[1:]:
        candidate_words = word_set(candidate["text"])
        is_duplicate = any(
            jaccard(candidate_words, word_set(k["text"])) >= similarity_threshold
            for k in kept
        )
        if not is_duplicate:
            kept.append(candidate)

    return kept


def rerank(
    query: str,
    chunks: List[dict],
    use_keyword_boost: bool = True,
    deduplicate: bool = True,
) -> List[dict]:
    """
    Apply the full reranking pipeline to retrieved chunks.

    Args:
        query:             User query string.
        chunks:            Chunks as returned by retriever.retrieve().
        use_keyword_boost: Whether to apply keyword-based score boosting.
        deduplicate:       Whether to remove near-duplicate chunks.

    Returns:
        Reranked (and optionally deduplicated) list of chunks.
    """
    if deduplicate:
        chunks = deduplicate_chunks(chunks)
    if use_keyword_boost:
        chunks = keyword_boost_rerank(query, chunks)
    return chunks
