"""
StudyRAG — College Semester RAG & Exam Preparation Assistant
Modern AI chat interface built with Streamlit.

Entry point: streamlit run app.py
"""

import os
import time
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# ── Page config (must be first Streamlit call) ─────────────────────────────────
st.set_page_config(
    page_title="StudyRAG — AI Study Assistant",
    page_icon=":material/school:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Imports (after page config) ────────────────────────────────────────────────
from document_processor import DocumentProcessor
from rag_engine import CollegeRAGEngine
from ui.chat import render_message, render_sources
from ui.components import load_css, render_banner
from ui.sidebar import render_sidebar
from ui.welcome import render_welcome

# Inject stylesheet once
load_css()


# ── Session state initialisation ───────────────────────────────────────────────
def _init_state():
    defaults = {
        "messages":      [],       # list of {role, content, sources, meta, feedback}
        "indexed_docs":  [],       # list of {name, chunks, type}
        "feedback":      {},       # {msg_idx: 1 | -1 | None}
        "pending_query": None,     # set by welcome screen example buttons
        "last_query":    None,     # for Regenerate button
        "api_key":       os.getenv("SARVAM_API_KEY", ""),
        # Settings (also written by sidebar sliders)
        "temperature":   0.4,
        "max_tokens":    4096,
        "top_k":         5,
        "scope":         "All Materials",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


_init_state()


# ── RAG engine (cached per API key) ────────────────────────────────────────────
@st.cache_resource
def _get_rag_engine(api_key: str) -> CollegeRAGEngine:
    return CollegeRAGEngine(api_key=api_key)


rag_engine = _get_rag_engine(st.session_state.api_key or "")
if st.session_state.api_key and st.session_state.api_key != rag_engine.api_key:
    rag_engine.update_api_key(st.session_state.api_key)

processor = DocumentProcessor(chunk_size=900, chunk_overlap=150)


# ── Sidebar ────────────────────────────────────────────────────────────────────
render_sidebar(rag_engine, processor)


# ── Main chat area ─────────────────────────────────────────────────────────────
messages = st.session_state.messages
is_indexed = bool(st.session_state.get("indexed_docs")) or rag_engine.collection.count() > 0

if not messages:
    if not st.session_state.get("api_key"):
        render_banner(
            "Add your Sarvam AI API key in the sidebar to upload PDFs and ask questions.",
            variant="info",
        )
    render_welcome(is_indexed=is_indexed)
else:
    for idx, msg in enumerate(messages):
        render_message(msg, idx)


# ── Chat input ─────────────────────────────────────────────────────────────────
user_input = st.chat_input(
    "Ask about your study materials…",
    disabled=not st.session_state.get("api_key"),
)

# Resolve active query: typed input takes priority over pending example/regenerate
query: str | None = user_input
if not query and st.session_state.pending_query:
    query = st.session_state.pending_query
    st.session_state.pending_query = None


# ── Process query ──────────────────────────────────────────────────────────────
if query:
    st.session_state.last_query = query

    # 1. User bubble
    user_msg = {"role": "user", "content": query, "sources": None, "meta": None}
    st.session_state.messages.append(user_msg)
    with st.chat_message("user", avatar=":material/person:"):
        st.markdown(query)

    # 2. Assistant response
    with st.chat_message("assistant", avatar=":material/school:"):
        t0 = time.time()
        retrieved = []
        try:
            with st.spinner("Searching knowledge base…"):
                doc_filter = {
                    "Syllabus Only": "syllabus",
                    "Notes Only":    "study_material",
                }.get(st.session_state.scope)

                retrieved = rag_engine.query(
                    query,
                    n_results=st.session_state.top_k,
                    doc_type_filter=doc_filter,
                )
        except Exception:
            st.error(
                "Could not search your documents. Please check your Sarvam AI API key and network connection.",
                icon=":material/error:",
            )
            retrieved = []

        retrieval_time = time.time() - t0

        # Generation phase (streaming)
        t1 = time.time()
        try:
            stream = rag_engine.generate_response_stream(
                prompt=query,
                retrieved_contexts=retrieved,
                max_tokens=int(st.session_state.max_tokens),
                temperature=float(st.session_state.temperature),
            )
            response_text = st.write_stream(stream)
        except Exception:
            response_text = (
                "Unable to generate a response right now. Please verify your API key and try again."
            )
            st.error(response_text, icon=":material/error:")

        gen_time = time.time() - t1
        total_time = retrieval_time + gen_time

        truncated = rag_engine.last_finish_reason == "length"
        if truncated:
            st.warning(
                "Response was cut off — increase **Max Response Tokens** in the sidebar "
                "or ask a more focused question.",
                icon=":material/content_cut:",
            )

        if retrieved:
            meta_for_sources = {
                "retrieval_time": retrieval_time,
                "gen_time":       gen_time,
                "total_time":     total_time,
                "truncated":      truncated,
            }
            render_sources(retrieved, meta_for_sources)

    # 3. Store assistant message in history and rerun so action bar & Export update immediately
    assistant_msg = {
        "role":    "assistant",
        "content": response_text,
        "sources": retrieved,
        "meta": {
            "retrieval_time": retrieval_time,
            "gen_time":       gen_time,
            "total_time":     total_time,
            "truncated":      truncated,
        },
    }
    st.session_state.messages.append(assistant_msg)
    st.rerun()
