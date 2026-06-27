"""
config.py
---------
Central configuration for the Voice-Enabled PDF RAG System.
All settings are loaded from environment variables with sensible defaults.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file if present
load_dotenv()

# ── Base paths ────────────────────────────────────────────────────────────────
BASE_DIR    = Path(__file__).parent.resolve()
DATA_PATH = BASE_DIR / "data"
CHROMA_PATH = BASE_DIR / "chroma_db"

# ── LLM (Groq) ────────────────────────────────────────────────────────────────
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
MODEL_NAME = os.getenv("MODEL_NAME", "llama-3.3-70b-versatile")
MAX_TOKENS   = int(os.getenv("MAX_TOKENS", "1024"))
TEMPERATURE  = float(os.getenv("TEMPERATURE", "0.2"))

# ── Authentication ────────────────────────────────────────────────────────────
AUTH_TIMEOUT = int(os.getenv("AUTH_TIMEOUT", "60"))

# ── Embeddings ────────────────────────────────────────────────────────────────
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

# ── Chunking ──────────────────────────────────────────────────────────────────
CHUNK_SIZE    = int(os.getenv("CHUNK_SIZE", "700"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "70"))

# ── Retrieval ─────────────────────────────────────────────────────────────────
TOP_K = int(os.getenv("TOP_K", "4"))

# ── ChromaDB collection name ──────────────────────────────────────────────────
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "pdf_rag_collection")

# ── TTS ───────────────────────────────────────────────────────────────────────
TTS_LANG = "en"

# ── Validation ────────────────────────────────────────────────────────────────
def validate_config() -> list[str]:
    """Return a list of configuration warnings/errors."""
    issues = []
    if not GROQ_API_KEY:
        issues.append("GROQ_API_KEY is not set. Set it via environment variable.")
    return issues
