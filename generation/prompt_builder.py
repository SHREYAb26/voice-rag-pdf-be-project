# # Constructs the system and user messages sent to the LLM.
# # Keeping prompt logic here makes it easy to iterate on prompts
# # without touching retrieval or generation logic.

# from typing import List, Dict


# #System prompt

# SYSTEM_PROMPT = """You are an expert document assistant. Your job is to answer the user's \
# questions accurately and concisely using ONLY the context extracted from their uploaded documents.

# Rules:
# - Base your answer strictly on the provided context.
# - If the context does not contain sufficient information to answer, say so clearly.
# - Do NOT hallucinate or invent facts not present in the context.
# - Cite the source file and page number when relevant.
# - Be concise. Prefer bullet points for multi-part answers.
# - If the user asks a follow-up, use both the context and previous conversation turns."""


# #Prompt builders

# def build_rag_messages(
#     query: str,
#     context: str,
#     chat_history: List[Dict[str, str]] | None = None,
# ) -> List[Dict[str, str]]:

#     # Build the full message list for a RAG query.
#     # Structure:
#     #   [system] → [previous assistant turns (optional)] → [user: context + query]
#     # Input:
#     #     query:        The user's current question.
#     #     context:      Retrieved document chunks (formatted string).
#     #     chat_history: Optional list of prior {role, content} turns (excluding system).
#     # Returns:
#     #     List of message dicts ready to send to the LLM.

#     # messages: List[Dict[str, str]] = [{"role": "system", "content": SYSTEM_PROMPT}]

#     # Inject prior conversation turns
#     if chat_history:
#         for turn in chat_history:
#             if turn.get("role") in ("user", "assistant"):
#                 messages.append(turn)

#     # Build the user content block
#     user_content = (
#         f"Context from document(s):\n\n{context}\n\n"
#         f"---\n\n"
#         f"Question: {query}"
#     )
#     messages.append({"role": "user", "content": user_content})
#     return messages


# def build_standalone_messages(query: str) -> List[Dict[str, str]]:
#     """
#     Build a simple message list for non-RAG (general) queries.
#     Args:
#         query: The user's question.
#     Returns:
#         Minimal message list with system + user turn.
#     """
#     return [
#         {"role": "system", "content": "You are a helpful AI assistant."},
#         {"role": "user", "content": query},
#     ]


# def format_chat_history_for_display(
#     history: List[Dict[str, str]],
# ) -> List[Dict[str, str]]:

#     # Filter and clean chat history for display purposes.
#     # Removes system messages and trims overly long content previews.
#     # Args:
#     #     history: Raw list of {role, content} dicts.
#     # Returns:
#     #     Cleaned list suitable for rendering in the UI.

#     return [
#         turn for turn in history if turn.get("role") in ("user", "assistant")
#     ]

"""
generation/prompt_builder.py
-----------------------------
Constructs the system and user messages sent to the LLM.
Keeping prompt logic here makes it easy to iterate on prompts
without touching retrieval or generation logic.
"""

from typing import List, Dict


# ── System prompt ─────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are an expert document assistant. Your job is to answer the user's \
questions accurately and concisely using ONLY the context extracted from their uploaded documents.

Rules:
- Base your answer strictly on the provided context.
- If the context does not contain sufficient information to answer, say so clearly.
- Do NOT hallucinate or invent facts not present in the context.
- Cite the source file and page number when relevant.
- Be concise. Prefer bullet points for multi-part answers.
- If the user asks a follow-up, use both the context and previous conversation turns."""


# ── Prompt builders ───────────────────────────────────────────────────────────

def build_rag_messages(
    query: str,
    context: str,
    chat_history: List[Dict[str, str]] | None = None,
) -> List[Dict[str, str]]:
    """
    Build the full message list for a RAG query.

    Structure:
      [system] → [previous assistant turns (optional)] → [user: context + query]

    Args:
        query:        The user's current question.
        context:      Retrieved document chunks (formatted string).
        chat_history: Optional list of prior {role, content} turns (excluding system).

    Returns:
        List of message dicts ready to send to the LLM.
    """
    messages: List[Dict[str, str]] = [{"role": "system", "content": SYSTEM_PROMPT}]

    # Inject prior conversation turns (skip system messages from history)
    if chat_history:
        for turn in chat_history:
            if turn.get("role") in ("user", "assistant"):
                messages.append(turn)

    # Build the user content block
    user_content = (
        f"Context from document(s):\n\n{context}\n\n"
        f"---\n\n"
        f"Question: {query}"
    )
    messages.append({"role": "user", "content": user_content})
    return messages


def build_standalone_messages(query: str) -> List[Dict[str, str]]:
    """
    Build a simple message list for non-RAG (general) queries.

    Args:
        query: The user's question.

    Returns:
        Minimal message list with system + user turn.
    """
    return [
        {"role": "system", "content": "You are a helpful AI assistant."},
        {"role": "user", "content": query},
    ]


def format_chat_history_for_display(
    history: List[Dict[str, str]],
) -> List[Dict[str, str]]:
    """
    Filter and clean chat history for display purposes.

    Removes system messages and trims overly long content previews.

    Args:
        history: Raw list of {role, content} dicts.

    Returns:
        Cleaned list suitable for rendering in the UI.
    """
    return [
        turn for turn in history if turn.get("role") in ("user", "assistant")
    ]
