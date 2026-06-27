"""
interface/app.py
----------------
Main Streamlit application entry point.
"""

import sys
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import streamlit as st

import config
from ingestion.pipeline import ingest_uploaded_file, get_collection_info, clear_collection
from generation.generator import stream_answer, get_source_chunks
from interface.voice import render_voice_input, speak_response, text_to_speech
from interface.ui_utils import (
    inject_css,
    render_header,
    render_chat_history,
    render_chat_message,
    render_sources,
    render_ingestion_result,
    render_collection_info,
    render_config_warnings,
)
from interface.auth import require_auth, update_activity, logout


st.set_page_config(
    page_title="PDF RAG Assistant",
    page_icon=":material/description:",
    layout="wide",
    initial_sidebar_state="auto",
)

inject_css()
require_auth()        
update_activity()     

def _init_session():
    defaults = {
        "chat_history": [],        
        "tts_enabled": True,
        "source_filter": None,
        "last_chunks": [],
        "voice_query": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

_init_session()


# ── Sidebar ──

with st.sidebar:
    st.markdown("### Upload Documents")
    uploaded_files = st.file_uploader(
        "PDF or DOCX files",
        type=["pdf", "docx", "doc"],
        accept_multiple_files=True,
        help="Upload one or more PDF/DOCX files to index.",
    )

    force_reindex = st.checkbox("Force re-index", value=False,
                                 help="Re-embed files even if already indexed.")

    if uploaded_files:
        if st.button("Index Documents", use_container_width=True, type="primary"):
            progress = st.progress(0, text="Starting ingestion…")
            for i, uf in enumerate(uploaded_files):
                progress.progress(
                    (i + 1) / len(uploaded_files),
                    text=f"Indexing {uf.name}…",
                )
                with st.spinner(f"Processing {uf.name}…"):
                    result = ingest_uploaded_file(uf, force_reindex=force_reindex)
                render_ingestion_result(result)
            progress.empty()
            st.rerun()

    st.divider()

    st.markdown("### Vector Store")
    info = get_collection_info()
    render_collection_info(info)

    indexed_files = info.get("indexed_files", [])
    if indexed_files:
        options = ["All documents"] + indexed_files
        selected = st.selectbox("Filter by document", options)
        st.session_state["source_filter"] = None if selected == "All documents" else selected

    if st.button("Clear All Indexed Data", use_container_width=True):
        if clear_collection():
            st.success("Collection cleared.")
            st.rerun()
        else:
            st.error("Failed to clear collection.")

    st.divider()

    st.markdown("### Voice Settings")
    st.session_state["tts_enabled"] = st.toggle(
        "Enable spoken responses", value=st.session_state["tts_enabled"]
    )

    top_k = st.slider("Chunks to retrieve (Top-K)", 1, 10, config.TOP_K)

    st.divider()

    if st.button("Clear Chat History", use_container_width=True):
        st.session_state["chat_history"] = []
        st.session_state["last_chunks"] = []
        st.rerun()

    col1, col2 = st.columns([2, 1])
    with col1:
        st.caption(f"Signed in as **{st.session_state.get('auth_username', '')}**")
    with col2:
        if st.button("Logout", use_container_width=True):
            logout()
    st.markdown(
        "<p style='color:var(--muted);font-size:0.75rem;text-align:center;'>PDF RAG Assistant</p>",
        unsafe_allow_html=True,
    )


# ── Main ──

render_header()

if info.get("total_chunks", 0) == 0:
    st.info("Upload a PDF or DOCX document using the sidebar to get started.")

chat_container = st.container()
with chat_container:
    render_chat_history(st.session_state["chat_history"])

voice_transcription = render_voice_input() or ""
if voice_transcription.strip():
    render_chat_message("user", voice_transcription)
    st.session_state["chat_history"].append(
        {"role": "user", "content": voice_transcription}
    )

query = st.chat_input("Ask a question about your documents…")
final_query = voice_transcription.strip() if voice_transcription.strip() else (query or "")

if final_query:
    if info.get("total_chunks", 0) == 0:
        st.warning("Please upload and index a document before asking questions.")
    else:
        if not voice_transcription.strip():
            render_chat_message("user", final_query)
            st.session_state["chat_history"].append({"role": "user", "content": final_query})

        chunks = get_source_chunks(
            final_query,
            top_k=top_k,
            source_filter=st.session_state["source_filter"],
        )
        st.session_state["last_chunks"] = chunks

        with st.chat_message("assistant"):
            response_placeholder = st.empty()
            full_response = ""

            with st.spinner("Generating answer…"):
                for token in stream_answer(
                    final_query,
                    chat_history=st.session_state["chat_history"][:-1],
                    top_k=top_k,
                    source_filter=st.session_state["source_filter"],
                ):
                    full_response += token
                    response_placeholder.markdown(full_response + "▌")

            response_placeholder.markdown(full_response)

        st.session_state["chat_history"].append(
            {"role": "assistant", "content": full_response}
        )

        if st.session_state["tts_enabled"] and full_response:
            with st.spinner("Generating audio response…"):
                audio_bytes = text_to_speech(full_response[:500])
            if audio_bytes:
                st.caption("Audio response")
                st.audio(audio_bytes, format="audio/mp3", autoplay=True)
            else:
                st.warning("Audio response could not be generated.")

if st.session_state["last_chunks"]:
    render_sources(st.session_state["last_chunks"])