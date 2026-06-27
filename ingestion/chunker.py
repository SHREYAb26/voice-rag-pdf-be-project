"""
ingestion/chunker.py
--------------------
Splits loaded documents into smaller, overlapping text chunks
suitable for embedding and retrieval.
"""

from typing import List

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config


def split_documents(
    documents: List[Document],
    chunk_size: int = config.CHUNK_SIZE,
    chunk_overlap: int = config.CHUNK_OVERLAP,
) -> List[Document]:
    """
    Split a list of documents into overlapping text chunks.

    Uses RecursiveCharacterTextSplitter which respects sentence and
    paragraph boundaries before falling back to character splits.

    Args:
        documents:     List of LangChain Document objects to split.
        chunk_size:    Maximum number of characters per chunk.
        chunk_overlap: Number of characters to overlap between consecutive chunks.

    Returns:
        List of chunk Document objects, each preserving the original metadata
        plus a `chunk_index` field.
    """
    if not documents:
        return []

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks = splitter.split_documents(documents)

    # Tag each chunk with its index for traceability
    for idx, chunk in enumerate(chunks):
        chunk.metadata["chunk_index"] = idx

    return chunks


def split_text(
    text: str,
    chunk_size: int = config.CHUNK_SIZE,
    chunk_overlap: int = config.CHUNK_OVERLAP,
) -> List[str]:
    """
    Split a raw string into overlapping text chunks.

    Useful for quick ad-hoc splitting without wrapping in Documents.

    Args:
        text:          The input text string.
        chunk_size:    Maximum characters per chunk.
        chunk_overlap: Overlap between consecutive chunks.

    Returns:
        List of text strings.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return splitter.split_text(text)


def get_chunk_stats(chunks: List[Document]) -> dict:
    """
    Return basic statistics about a list of chunks.

    Args:
        chunks: List of chunk Documents.

    Returns:
        Dict with keys: total_chunks, avg_length, min_length, max_length.
    """
    if not chunks:
        return {"total_chunks": 0, "avg_length": 0, "min_length": 0, "max_length": 0}

    lengths = [len(c.page_content) for c in chunks]
    return {
        "total_chunks": len(chunks),
        "avg_length": int(sum(lengths) / len(lengths)),
        "min_length": min(lengths),
        "max_length": max(lengths),
    }
