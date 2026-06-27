"""
ingestion/pipeline.py
---------------------
Orchestrates the full ingestion pipeline:
  load → chunk → embed → store in ChromaDB

Includes deduplication so documents are not re-indexed on re-run.
"""

import hashlib
import os
import tempfile
from pathlib import Path
from typing import List, Optional

from langchain_core.documents import Document

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config
from ingestion.loader import load_document
from ingestion.chunker import split_documents, get_chunk_stats
from ingestion.embedder import get_embedder


# ── ChromaDB helpers ──────────────────────────────────────────────────────────

def _get_chroma_collection():
    """
    Return (or create) the persistent ChromaDB collection.

    Returns:
        chromadb.Collection instance.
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


def _file_hash(file_path: str) -> str:
    """
    Compute MD5 hash of a file for deduplication.

    Args:
        file_path: Path to the file.

    Returns:
        Hexadecimal MD5 digest string.
    """
    hasher = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def _is_already_indexed(collection, file_hash: str) -> bool:
    """
    Check whether a file (by hash) is already present in ChromaDB.

    Args:
        collection: ChromaDB collection object.
        file_hash:  MD5 hash of the file.

    Returns:
        True if already indexed, False otherwise.
    """
    results = collection.get(where={"file_hash": file_hash}, limit=1)
    return len(results["ids"]) > 0


def ingest_file(
    file_path: str,
    force_reindex: bool = False,
) -> dict:
    """
    Run the full ingestion pipeline for a single file.

    Steps:
      1. Compute file hash → skip if already indexed (unless force_reindex).
      2. Load document pages.
      3. Split into chunks.
      4. Embed chunks via sentence-transformers.
      5. Store vectors + metadata in ChromaDB.

    Args:
        file_path:      Path to a PDF or DOCX file.
        force_reindex:  If True, re-embed even if hash already present.

    Returns:
        Dict with keys: status, file, chunks_added, stats.
    """
    os.makedirs(config.CHROMA_PATH, exist_ok=True)
    os.makedirs(config.DATA_PATH, exist_ok=True)

    collection = _get_chroma_collection()
    embedder   = get_embedder()
    fhash      = _file_hash(file_path)

    if not force_reindex and _is_already_indexed(collection, fhash):
        return {
            "status": "skipped",
            "file": Path(file_path).name,
            "chunks_added": 0,
            "message": "Already indexed. Pass force_reindex=True to re-embed.",
        }

    # Load & chunk
    docs   = load_document(file_path)
    chunks = split_documents(docs)
    print(f"Total chunks: {len(chunks)}")

    for c in chunks[:10]:
        print("=" * 80)
        print("PAGE:", c.metadata.get("page"))
        print(c.page_content[:500])
    stats  = get_chunk_stats(chunks)

    if not chunks:
        return {
            "status": "error",
            "file": Path(file_path).name,
            "message": "No text could be extracted from the document.",
        }

    # Prepare data for ChromaDB
    texts      = [c.page_content for c in chunks]
    embeddings = embedder.embed_documents(texts)
    ids        = [f"{fhash}_{i}" for i in range(len(chunks))]
    metadatas  = [
        {
            **c.metadata,
            "file_hash": fhash,
            "source_file": Path(file_path).name,
            "chunk_index": i,
        }
        for i, c in enumerate(chunks)
    ]

    # Upsert into ChromaDB (handles both add and update)
    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=texts,
        metadatas=metadatas,
    )

    return {
        "status": "success",
        "file": Path(file_path).name,
        "chunks_added": len(chunks),
        "stats": stats,
    }


# def ingest_uploaded_file(uploaded_file, force_reindex: bool = False) -> dict:
#     """
#     Ingest a Streamlit UploadedFile object.

#     Saves the upload to a temp file, then calls ingest_file().

#     Args:
#         uploaded_file:  Streamlit UploadedFile (has .name and .read()).
#         force_reindex:  If True, always re-embed.

#     Returns:
#         Same dict as ingest_file().
#     """
#     suffix = Path(uploaded_file.name).suffix
#     with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
#         tmp.write(uploaded_file.read())
#         tmp_path = tmp.name

#     try:
#         result = ingest_file(tmp_path, force_reindex=force_reindex)
#         # Overwrite temp name with original filename in result
#         result["file"] = uploaded_file.name
#         return result
#     finally:
#         os.unlink(tmp_path)
def ingest_uploaded_file(uploaded_file, force_reindex: bool = False) -> dict:
    """
    Ingest a Streamlit UploadedFile object.

    Saves the upload to a temp file, then calls ingest_file()
    but preserves the original filename in all ChromaDB metadata.

    Args:
        uploaded_file:  Streamlit UploadedFile (has .name and .read()).
        force_reindex:  If True, always re-embed.

    Returns:
        Same dict as ingest_file().
    """
    original_name = uploaded_file.name  # e.g. "my_document.pdf"
    suffix = Path(original_name).suffix

    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded_file.read())
        tmp_path = tmp.name

    try:
        os.makedirs(config.CHROMA_PATH, exist_ok=True)
        os.makedirs(config.DATA_PATH, exist_ok=True)

        collection = _get_chroma_collection()
        embedder   = get_embedder()
        fhash      = _file_hash(tmp_path)

        if not force_reindex and _is_already_indexed(collection, fhash):
            return {
                "status": "skipped",
                "file": original_name,
                "chunks_added": 0,
                "message": "Already indexed. Pass force_reindex=True to re-embed.",
            }

        # Load & chunk using temp path
        docs   = load_document(tmp_path)
        chunks = split_documents(docs)
        stats  = get_chunk_stats(chunks)

        if not chunks:
            return {
                "status": "error",
                "file": original_name,
                "message": "No text could be extracted from the document.",
            }

        texts      = [c.page_content for c in chunks]
        embeddings = embedder.embed_documents(texts)
        ids        = [f"{fhash}_{i}" for i in range(len(chunks))]

        # ✅ Always use original_name in metadata, never the temp path
        metadatas = [
            {
                **c.metadata,
                "file_hash":   fhash,
                "source_file": original_name,   # ← fix is here
                "chunk_index": i,
            }
            for i, c in enumerate(chunks)
        ]

        collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
        )

        return {
            "status":       "success",
            "file":         original_name,
            "chunks_added": len(chunks),
            "stats":        stats,
        }

    finally:
        os.unlink(tmp_path)  # always clean up temp file

def get_collection_info() -> dict:
    """
    Return metadata about the current ChromaDB collection.

    Returns:
        Dict with total_chunks and indexed_files (unique source files).
    """
    try:
        collection = _get_chroma_collection()
        total = collection.count()
        # Retrieve all metadata to list unique files
        if total > 0:
            results = collection.get(include=["metadatas"])
            files = list({m.get("source_file", "unknown") for m in results["metadatas"]})
        else:
            files = []
        return {"total_chunks": total, "indexed_files": files}
    except Exception as exc:
        return {"total_chunks": 0, "indexed_files": [], "error": str(exc)}


def clear_collection() -> bool:
    """
    Delete and recreate the ChromaDB collection (full reset).

    Returns:
        True on success, False on failure.
    """
    try:
        import chromadb
        from chromadb.config import Settings

        client = chromadb.PersistentClient(
            path=config.CHROMA_PATH,
            settings=Settings(anonymized_telemetry=False),
        )
        client.delete_collection(config.COLLECTION_NAME)
        client.get_or_create_collection(
            name=config.COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )
        return True
    except Exception as exc:
        print(f"[pipeline] Failed to clear collection: {exc}")
        return False
