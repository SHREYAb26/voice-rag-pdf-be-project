"""
interface/ui_utils.py
---------------------
Reusable Streamlit UI helper functions:
  - Chat message rendering
  - Source citation cards
  - Status / progress indicators
  - CSS injection

Visual design only lives here (CUSTOM_CSS). Logic and data flow are
untouched in app.py — this module just changes how things look.
"""

from typing import List, Dict
import streamlit as st


# ---------------------------------------------------------------------------
# Design tokens + styling
#
# Palette: paper background, deep teal accent, serif headings / sans body /
# mono for anything technical (filenames, page numbers, scores).
# ---------------------------------------------------------------------------

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Source+Serif+4:wght@500;600;700&family=Inter:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap');

:root {
    --bg:           #F4F3EF;   /* Deeper, warmer premium paper tone */
    --surface:      #FFFFFF;
    --ink:          #1A1F2C;
    --accent:       #0F766E;   /* More saturated Teal for high visibility */
    --accent-soft:  #E6F4F1;   /* Richer ambient teal backing */
    --accent-bdr:   #99D1C9;   /* Defined teal perimeter borders */
    --accent2:      #D946EF;   /* Vibrant Indigo/Magenta variant or Pure Deep Orange Clay: Let's use vibrant #C2410C */
    --accent2:      #C2410C;   /* Rich Burnt Terracotta Clay */
    --accent2-soft: #FDF2E9;   /* Warm desert sunset backdrop */
    --accent2-bdr:  #F5C299;   /* Defined terracotta framework */
    --accent3:      #B45309;   /* Deep Amber Ochre */
    --accent3-soft: #FEF3C7;   /* Rich honey gold backdrop */
    --accent3-bdr:  #F59E0B;   /* Vibrant ochre baseline */
    --muted:        #78716C;
    --border:       #DBD7CE;   /* Higher contrast containment rules */
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    color: var(--ink);
}

[data-testid="stAppViewContainer"],
[data-testid="stHeader"],
[data-testid="stBottom"],
[data-testid="stBottomBlockContainer"] {
    background: var(--bg);
}

/* Main content sits on a distinct white card above the paper backdrop */
[data-testid="stMain"] .block-container {
    background: var(--surface);
    border-radius: 14px;
    border: 1px solid var(--border);
    box-shadow: 0 10px 30px rgba(27, 31, 41, 0.05);
    padding: 2.5rem 3.5rem 3rem;
    margin-top: 1.5rem;
    position: relative;
    overflow: hidden;
}

/* Thick three-color accent strip across the top of the content card */
[data-testid="stMain"] .block-container::before {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 6px;
    background: linear-gradient(90deg, var(--accent) 0%, var(--accent3) 50%, var(--accent2) 100%);
}

h4, h5, h6 {
    font-family: 'Source Serif 4', serif;
    font-weight: 600;
    color: var(--ink) !important;
}

/* Chat input bar pinned to the bottom of the page */
[data-testid="stChatInput"] {
    background: var(--accent-soft);
    border: 2px solid var(--accent-bdr) !important;
    border-radius: 10px;
    box-shadow: 0 4px 12px rgba(15, 118, 110, 0.06);
}
[data-testid="stChatInput"] textarea {
    color: var(--ink) !important;
}

/* Custom components (voice recorder container) */
.voice-wrapper {
    background-color: var(--accent2-soft);
    border: 2px solid var(--accent2-bdr);
    border-left: 6px solid var(--accent2);
    border-radius: 8px;
    padding: 1.5rem;
    margin: 1.2rem 0 1.8rem 0;
    box-shadow: 0 2px 8px rgba(194, 65, 12, 0.04);
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, var(--accent-soft) 0%, #FAF9F5 50%, var(--accent3-soft) 100%);
    border-right: 2px solid var(--border);
}
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    font-family: 'Source Serif 4', serif;
    color: var(--ink);
}
[data-testid="stSidebar"] label {
    color: var(--ink);
    font-weight: 600;
}

/* Sidebar section markers styling */
[data-testid="stSidebar"] h3 {
    padding-left: 0.8rem;
    border-left: 4px solid var(--accent);
    margin-top: 1.8rem;
    font-size: 1.15rem;
}
[data-testid="stSidebar"] h3:nth-of-type(2) {
    border-left-color: var(--accent3);
}
[data-testid="stSidebar"] h3:nth-of-type(3) {
    border-left-color: var(--accent2);
}

/* ── Headings ── */
h1, h2, h3 {
    font-family: 'Source Serif 4', serif;
    font-weight: 700;
    color: var(--ink);
}

/* ── Header ── */
.app-header {
    padding: 0 0 1.8rem;
    border-bottom: 2px solid var(--accent-soft);
    margin-bottom: 2rem;
}
.app-header h1 {
    font-family: 'Source Serif 4', serif;
    font-weight: 700;
    font-size: 2.4rem;
    color: var(--accent);
    margin-bottom: 0.4rem;
    display: inline-block;
}
.app-header p {
    color: var(--muted);
    font-size: 1rem;
    font-weight: 500;
    margin: 0.4rem 0 0;
}

/* ── Native chat messages (st.chat_message) ── */
[data-testid="stChatMessage"] {
    border-radius: 10px;
    padding: 1rem 1.25rem;
    margin-bottom: 0.85rem;
    box-shadow: 0 2px 4px rgba(0,0,0,0.01);
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
    background-color: var(--accent2-soft);
    border: 1px solid var(--accent2-bdr);
    border-left: 5px solid var(--accent2);
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
    background-color: var(--accent-soft);
    border: 1px solid var(--accent-bdr);
    border-left: 5px solid var(--accent);
}

/* ── Source citation cards ── */
.source-card {
    background: #FFFDF9; /* Warm highlighting page tone */
    border: 1px solid var(--accent3-bdr);
    border-left: 5px solid var(--accent3);
    border-radius: 8px;
    padding: 16px 20px;
    margin: 12px 0;
    font-size: 0.92rem;
    color: var(--ink);
    box-shadow: 0 2px 6px rgba(180, 83, 9, 0.03);
}
.source-meta {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.78rem;
    color: var(--ink);
    font-weight: 500;
    letter-spacing: 0.01em;
}
.source-meta b {
    color: var(--accent3);
    font-weight: 700;
    background: var(--accent3-soft);
    padding: 2px 6px;
    border-radius: 4px;
}
.source-bar-track {
    width: 100%;
    height: 6px;
    background: var(--border);
    border-radius: 3px;
    margin: 10px 0 14px;
    overflow: hidden;
}
.source-bar-fill {
    height: 100%;
    background: linear-gradient(90deg, var(--accent3-bdr), var(--accent3));
}
.source-text {
    line-height: 1.65;
    color: var(--ink);
}

/* ── Native alert boxes overriding via structural properties ── */
[data-testid="stAlertContainer"] {
    border-radius: 8px;
    font-size: 0.95rem;
    font-weight: 500;
}
[data-testid="stAlertContainer"]:has([data-testid="stNotificationContentSuccess"]) {
    border: 1px solid var(--accent-bdr) !important;
    border-left: 5px solid var(--accent) !important;
    background-color: var(--accent-soft) !important;
    color: var(--accent) !important;
}
[data-testid="stAlertContainer"]:has([data-testid="stNotificationContentInfo"]) {
    border: 1px solid var(--accent3-bdr) !important;
    border-left: 5px solid var(--accent3) !important;
    background-color: var(--accent3-soft) !important;
    color: var(--accent3) !important;
}
[data-testid="stAlertContainer"]:has([data-testid="stNotificationContentWarning"]) {
    border: 1px solid var(--accent2-bdr) !important;
    border-left: 5px solid var(--accent2) !important;
    background-color: var(--accent2-soft) !important;
    color: var(--accent2) !important;
}

/* ── Buttons ── */
.stButton button {
    font-family: 'Inter', sans-serif;
    font-weight: 600;
    border-radius: 6px;
    border: 2px solid var(--accent);
    color: var(--accent);
    background-color: var(--surface);
    transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
}
.stButton button:hover {
    border-color: var(--accent);
    color: var(--surface);
    background-color: var(--accent);
    box-shadow: 0 4px 12px rgba(15, 118, 110, 0.15);
}
.stButton button[kind="primary"] {
    background-color: var(--accent3);
    border-color: var(--accent3);
    color: var(--surface);
}
.stButton button[kind="primary"]:hover {
    background-color: #92400E;
    border-color: #92400E;
    box-shadow: 0 4px 12px rgba(180, 83, 9, 0.2);
}

/* ── Inputs ── */
div[data-testid="stTextInput"] input {
    border: 2px solid var(--border);
    border-radius: 6px;
    background-color: var(--surface);
    font-weight: 500;
}
div[data-testid="stTextInput"] input:focus {
    border-color: var(--accent);
    box-shadow: 0 0 0 2px var(--accent-soft);
}

/* ── System Metrics ── */
[data-testid="stMetricValue"] {
    font-family: 'IBM Plex Mono', monospace;
    font-weight: 600 !important;
    font-size: 2.2rem !important;
}
[data-testid="stSidebar"] [data-testid="stMetricValue"] {
    color: var(--accent) !important;
    background: var(--accent-soft);
    padding: 4px 12px;
    border-radius: 6px;
    display: inline-block;
    border: 1px solid var(--accent-bdr);
}
.ingestion-metrics [data-testid="stMetricValue"] {
    color: var(--accent3) !important;
    background: var(--accent3-soft);
    padding: 4px 12px;
    border-radius: 6px;
    display: inline-block;
    border: 1px solid var(--accent3-bdr);
}

hr { border-color: var(--border); border-width: 2px; }
footer { visibility: hidden; }
</style>
"""


def inject_css() -> None:
    """Inject custom CSS into the Streamlit app."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def render_header() -> None:
    """Render the app title and subtitle."""
    st.markdown(
        """
        <div class="app-header">
            <h1>PDF RAG Assistant</h1>
            <p>Ask questions about your documents by typing or speaking — answers are
            generated from the passages retrieved below.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_chat_message(role: str, content: str) -> None:
    """
    Render a single chat message.
    """
    with st.chat_message(role):
        st.markdown(content)


def render_chat_history(history: List[Dict[str, str]]) -> None:
    """
    Render all messages in the chat history.
    """
    for message in history:
        if message["role"] in ("user", "assistant"):
            render_chat_message(message["role"], message["content"])


def render_sources(chunks: List[dict]) -> None:
    """
    Render retrieved source chunks as expandable citation cards.
    """
    if not chunks:
        return

    with st.expander(f"Sources ({len(chunks)} passages retrieved)", expanded=False):
        for i, chunk in enumerate(chunks, 1):
            source = chunk["metadata"].get("source_file", "unknown")
            page = chunk["metadata"].get("page", "?")
            score = chunk.get("rerank_score", chunk.get("score", 0))
            text = chunk["text"][:300] + ("…" if len(chunk["text"]) > 300 else "")
            fill_pct = max(0, min(100, round(float(score) * 100)))

            st.markdown(
                f"""
                <div class="source-card">
                    <div class="source-meta">
                        Passage {i} &nbsp;·&nbsp; <b>{source}</b> &nbsp;·&nbsp;
                        page {page} &nbsp;·&nbsp; relevance {score:.2f}
                    </div>
                    <div class="source-bar-track">
                        <div class="source-bar-fill" style="width:{fill_pct}%;"></div>
                    </div>
                    <div class="source-text">{text}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_ingestion_result(result: dict) -> None:
    """
    Display the result of an ingestion pipeline run.
    """
    status = result.get("status")
    fname = result.get("file", "unknown")

    if status == "success":
        n = result.get("chunks_added", 0)
        st.success(f"**{fname}** indexed — {n} chunks added.")
        if stats := result.get("stats"):
            st.markdown('<div class="ingestion-metrics">', unsafe_allow_html=True)
            cols = st.columns(4)
            cols[0].metric("Total chunks", stats["total_chunks"])
            cols[1].metric("Avg length", f"{stats['avg_length']} chars")
            cols[2].metric("Min length", f"{stats['min_length']} chars")
            cols[3].metric("Max length", f"{stats['max_length']} chars")
            st.markdown('</div>', unsafe_allow_html=True)

    elif status == "skipped":
        st.info(f"**{fname}** is already indexed. No recomputation needed.")

    elif status == "error":
        st.error(f"Could not index **{fname}**: {result.get('message', 'unknown error')}")

    else:
        st.warning(f"Unexpected status '{status}' for **{fname}**.")


def render_collection_info(info: dict) -> None:
    """
    Display ChromaDB collection statistics in the sidebar.
    """
    total = info.get("total_chunks", 0)
    files = info.get("indexed_files", [])

    st.sidebar.metric("Indexed chunks", total)
    if files:
        st.sidebar.markdown("<br>**Indexed files**", unsafe_allow_html=True)
        for f in files:
            st.sidebar.markdown(f"- `{f}`")
    else:
        st.sidebar.caption("No documents indexed yet.")


def render_config_warnings(warnings: List[str]) -> None:
    """
    Display configuration warnings.
    """
    for w in warnings:
        st.warning(w)