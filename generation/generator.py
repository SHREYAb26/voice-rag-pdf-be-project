# """
# generation/generator.py
# ------------------------
# High-level answer generation functions.
# Wires together retrieval → prompt building → LLM call.
# """

# from typing import Generator, List, Dict, Tuple
# import os, sys

# sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
# import config
# from retrieval.retriever import retrieve, format_context
# from retrieval.ranker import rerank
# from generation.llm_client import get_llm_client, BaseLLMClient
# from generation.prompt_builder import build_rag_messages


# # ── Module-level cached client ─────────────────────────────────────────────────
# _llm_client: BaseLLMClient | None = None


# def _get_client() -> BaseLLMClient:
#     """Return a cached LLM client (lazy init)."""
#     global _llm_client
#     if _llm_client is None:
#         _llm_client = get_llm_client("groq")
#     return _llm_client


# # ── Public functions ───────────────────────────────────────────────────────────

# def generate_answer(
#     query: str,
#     chat_history: List[Dict[str, str]] | None = None,
#     top_k: int = config.TOP_K,
#     source_filter: str | None = None,
# ) -> Tuple[str, List[dict]]:
#     """
#     Full RAG pipeline: retrieve → rerank → generate (blocking).

#     Args:
#         query:         User query string.
#         chat_history:  Prior conversation turns for multi-turn context.
#         top_k:         Number of chunks to retrieve.
#         source_filter: Limit retrieval to a specific document filename.

#     Returns:
#         Tuple of (answer_string, retrieved_chunks_list).
#     """
#     # 1. Retrieve
#     raw_chunks = retrieve(query, top_k=top_k, source_filter=source_filter)

#     # 2. Rerank
#     chunks = rerank(query, raw_chunks)

#     # 3. Format context
#     context = format_context(chunks)

#     # 4. Build prompt
#     messages = build_rag_messages(query, context, chat_history)

#     # 5. Call LLM
#     client = _get_client()
#     answer = client.complete(messages)

#     return answer, chunks


# def stream_answer(
#     query: str,
#     chat_history: List[Dict[str, str]] | None = None,
#     top_k: int = config.TOP_K,
#     source_filter: str | None = None,
# ) -> Generator[str, None, None]:
#     """
#     Full RAG pipeline with streaming output.

#     Yields tokens one by one, suitable for Streamlit's st.write_stream().

#     Args:
#         query:         User query string.
#         chat_history:  Prior conversation turns.
#         top_k:         Number of chunks to retrieve.
#         source_filter: Limit retrieval to a specific document filename.

#     Yields:
#         Token strings from the LLM.

#     Note:
#         Retrieved chunks are not directly returned by this generator.
#         If you need them, call retrieve() separately before streaming.
#     """
#     # Retrieve & rerank
#     raw_chunks = retrieve(query, top_k=top_k, source_filter=source_filter)
#     chunks     = rerank(query, raw_chunks)
#     context    = format_context(chunks)

#     messages = build_rag_messages(query, context, chat_history)

#     client = _get_client()
#     yield from client.stream(messages)


# def get_source_chunks(
#     query: str,
#     top_k: int = config.TOP_K,
#     source_filter: str | None = None,
# ) -> List[dict]:
#     """
#     Retrieve and rerank chunks without calling the LLM.
#     Useful for displaying sources independently in the UI.

#     Args:
#         query:         User query string.
#         top_k:         Number of chunks.
#         source_filter: Restrict to one source file.

#     Returns:
#         Reranked list of chunk dicts.
#     """
#     raw = retrieve(query, top_k=top_k, source_filter=source_filter)
#     return rerank(query, raw)

"""
generation/generator.py
------------------------
High-level answer generation functions.
Wires together retrieval → prompt building → LLM call.
"""

from typing import Generator, List, Dict, Tuple
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config
from retrieval.retriever import retrieve, format_context
from retrieval.ranker import rerank
from generation.llm_client import get_llm_client, BaseLLMClient
from generation.prompt_builder import build_rag_messages


# ── Module-level cached client ─────────────────────────────────────────────────
_llm_client: BaseLLMClient | None = None


def _get_client() -> BaseLLMClient:
    """Return a cached LLM client (lazy init)."""
    global _llm_client
    if _llm_client is None:
        _llm_client = get_llm_client("groq")
    return _llm_client


# ── Public functions ───────────────────────────────────────────────────────────

def generate_answer(
    query: str,
    chat_history: List[Dict[str, str]] | None = None,
    top_k: int = config.TOP_K,
    source_filter: str | None = None,
) -> Tuple[str, List[dict]]:
    """
    Full RAG pipeline: retrieve → rerank → generate (blocking).

    Args:
        query:         User query string.
        chat_history:  Prior conversation turns for multi-turn context.
        top_k:         Number of chunks to retrieve.
        source_filter: Limit retrieval to a specific document filename.

    Returns:
        Tuple of (answer_string, retrieved_chunks_list).
    """
    # 1. Retrieve
    raw_chunks = retrieve(query, top_k=top_k, source_filter=source_filter)

    # 2. Rerank
    chunks = rerank(query, raw_chunks)

    # 3. Format context
    context = format_context(chunks)

    # 4. Build prompt
    messages = build_rag_messages(query, context, chat_history)

    # 5. Call LLM
    client = _get_client()
    answer = client.complete(messages)

    return answer, chunks


def stream_answer(
    query: str,
    chat_history: List[Dict[str, str]] | None = None,
    top_k: int = config.TOP_K,
    source_filter: str | None = None,
) -> Generator[str, None, None]:
    """
    Full RAG pipeline with streaming output.

    Yields tokens one by one, suitable for Streamlit's st.write_stream().

    Args:
        query:         User query string.
        chat_history:  Prior conversation turns.
        top_k:         Number of chunks to retrieve.
        source_filter: Limit retrieval to a specific document filename.

    Yields:
        Token strings from the LLM.

    Note:
        Retrieved chunks are not directly returned by this generator.
        If you need them, call retrieve() separately before streaming.
    """
    # Retrieve & rerank
    raw_chunks = retrieve(query, top_k=top_k, source_filter=source_filter)
    chunks     = rerank(query, raw_chunks)
    context    = format_context(chunks)

    messages = build_rag_messages(query, context, chat_history)

    client = _get_client()
    yield from client.stream(messages)


def get_source_chunks(
    query: str,
    top_k: int = config.TOP_K,
    source_filter: str | None = None,
) -> List[dict]:
    """
    Retrieve and rerank chunks without calling the LLM.
    Useful for displaying sources independently in the UI.

    Args:
        query:         User query string.
        top_k:         Number of chunks.
        source_filter: Restrict to one source file.

    Returns:
        Reranked list of chunk dicts.
    """
    raw = retrieve(query, top_k=top_k, source_filter=source_filter)
    return rerank(query, raw)
