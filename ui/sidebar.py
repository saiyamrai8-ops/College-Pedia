"""
Sidebar UI component — API / Documents / Model / Retrieval / Session sections.
Writes settings directly to st.session_state; returns nothing.
"""

import streamlit as st
from document_processor import DocumentProcessor
from rag_engine import CollegeRAGEngine
from ui.components import (
    render_api_key_header,
    render_banner,
    render_indexed_doc_row,
    render_section_label,
    render_sidebar_brand,
)

# Default settings — written to session_state on first load
SETTING_DEFAULTS = {
    "temperature": 0.4,
    "max_tokens": 4096,
    "top_k": 5,
    "scope": "All Materials",
}


def _init_settings():
    for k, v in SETTING_DEFAULTS.items():
        if k not in st.session_state:
            st.session_state[k] = v


def render_sidebar(rag_engine: CollegeRAGEngine, processor: DocumentProcessor) -> None:
    """Render the full sidebar. Mutates st.session_state settings in-place."""
    _init_settings()
    if "api_key" not in st.session_state:
        st.session_state["api_key"] = ""

    with st.sidebar:
        # ── Brand ─────────────────────────────────────────────────────────────
        render_sidebar_brand()
        st.divider()

        # ── SECTION: API ──────────────────────────────────────────────────────
        render_section_label("API")
        with st.container(key="api-key-card"):
            render_api_key_header(bool(st.session_state.get("api_key")))
            api_key = st.text_input(
                "Sarvam AI API Key",
                type="password",
                placeholder="Paste your Sarvam API key…",
                help="Get your free key at https://dashboard.sarvam.ai/",
                key="api_key",
                label_visibility="collapsed",
            )

        if api_key and api_key != rag_engine.api_key:
            rag_engine.update_api_key(api_key)

        if not api_key:
            render_banner(
                "Enter your Sarvam AI API key to enable document indexing and chat.",
                variant="warn",
            )
            st.caption("[Get a free Sarvam API key](https://dashboard.sarvam.ai/)")
            return  # Don't render rest of sidebar until key is set

        st.divider()

        # ── SECTION: Documents ────────────────────────────────────────────────
        render_section_label("Documents")

        syllabus_files = st.file_uploader(
            "Semester Syllabus (PDF)",
            type=["pdf"],
            accept_multiple_files=True,
            help="Course outline, unit weightage, syllabus breakdown",
        )

        notes_files = st.file_uploader(
            "Lecture Notes / Study Material (PDF)",
            type=["pdf"],
            accept_multiple_files=True,
            help="Lecture slides, notes, reference chapters",
        )

        has_staged_files = bool(syllabus_files or notes_files)
        if st.button(
            "Index Documents",
            icon=":material/bolt:",
            type="primary",
            use_container_width=True,
            disabled=not has_staged_files,
        ):
            if not syllabus_files and not notes_files:
                st.warning("Please upload at least one PDF first.", icon=":material/warning:")
            else:
                _index_documents(rag_engine, processor, syllabus_files or [], notes_files or [])

        # Indexed docs status
        chunk_count = rag_engine.collection.count()
        if chunk_count > 0:
            st.metric(
                "Indexed Chunks",
                chunk_count,
                help="Total text chunks stored in the vector database",
            )
            indexed = st.session_state.get("indexed_docs", [])
            if indexed:
                with st.expander(
                    f"{len(indexed)} indexed file(s)",
                    icon=":material/folder_open:",
                    expanded=False,
                ):
                    for doc in indexed:
                        render_indexed_doc_row(doc)
        else:
            st.caption("No documents indexed yet. Upload PDFs above to ground answers.")

        if st.button(
            "Reset Knowledge Base",
            icon=":material/delete_sweep:",
            use_container_width=True,
        ):
            rag_engine.clear_database()
            st.session_state.indexed_docs = []
            st.toast("Knowledge base cleared", icon=":material/delete_sweep:")
            st.rerun()

        st.divider()

        # ── SECTION: Model ────────────────────────────────────────────────────
        render_section_label("Model")

        st.session_state.temperature = st.slider(
            "Temperature",
            min_value=0.0,
            max_value=1.0,
            value=float(st.session_state.temperature),
            step=0.05,
            help="Higher = more creative & varied answers. Lower = more focused & factual.",
        )
        st.session_state.max_tokens = st.slider(
            "Max Response Tokens",
            min_value=256,
            max_value=4096,
            value=int(st.session_state.max_tokens),
            step=256,
            help="Maximum tokens in the response. Increase if answers are truncated mid-sentence.",
        )

        st.divider()

        # ── SECTION: Retrieval ────────────────────────────────────────────────
        render_section_label("Retrieval")

        st.session_state.top_k = st.slider(
            "Top K Chunks",
            min_value=1,
            max_value=10,
            value=int(st.session_state.top_k),
            help="How many document chunks to retrieve and feed to the model per query.",
        )
        scope_options = ["All Materials", "Syllabus Only", "Notes Only"]
        st.session_state.scope = st.radio(
            "Search In",
            options=scope_options,
            index=scope_options.index(st.session_state.scope),
            horizontal=True,
        )

        st.divider()

        # ── SECTION: Session ──────────────────────────────────────────────────
        render_section_label("Session")

        col1, col2 = st.columns(2)
        with col1:
            if st.button(
                "Clear Chat",
                icon=":material/delete_outline:",
                use_container_width=True,
            ):
                st.session_state.messages = []
                st.session_state.feedback = {}
                st.session_state.last_query = None
                st.rerun()
        with col2:
            msgs = st.session_state.get("messages", [])
            if msgs:
                md = _export_chat_md(msgs)
                st.download_button(
                    "Export",
                    data=md,
                    file_name="studyrag_chat.md",
                    mime="text/markdown",
                    icon=":material/download:",
                    use_container_width=True,
                )
            else:
                st.button(
                    "Export",
                    icon=":material/download:",
                    disabled=True,
                    use_container_width=True,
                )


# ── Helpers ───────────────────────────────────────────────────────────────────

def _index_documents(
    rag_engine: CollegeRAGEngine,
    processor: DocumentProcessor,
    syllabus_files: list,
    notes_files: list,
) -> None:
    total = len(syllabus_files) + len(notes_files)
    all_chunks = []
    new_docs = []
    done = 0

    try:
        with st.status("Indexing course documents…", expanded=True) as status:
            for f in syllabus_files:
                status.write(f"Reading syllabus: `{f.name}` ({done + 1}/{total})")
                chunks = processor.extract_text_from_pdf_stream(
                    f, source_name=f.name, doc_type="syllabus"
                )
                all_chunks.extend(chunks)
                new_docs.append({"name": f.name, "chunks": len(chunks), "type": "syllabus"})
                done += 1

            for f in notes_files:
                status.write(f"Reading notes: `{f.name}` ({done + 1}/{total})")
                chunks = processor.extract_text_from_pdf_stream(
                    f, source_name=f.name, doc_type="study_material"
                )
                all_chunks.extend(chunks)
                new_docs.append({"name": f.name, "chunks": len(chunks), "type": "study_material"})
                done += 1

            status.write(f"Generating embeddings for {len(all_chunks)} chunks…")
            count = rag_engine.add_chunks(all_chunks)

            # Merge into indexed_docs list (avoid duplicates)
            existing = {d["name"] for d in st.session_state.get("indexed_docs", [])}
            for doc in new_docs:
                if doc["name"] not in existing:
                    st.session_state.indexed_docs.append(doc)

            status.update(
                label=f"Indexed {count} chunks from {len(new_docs)} file(s)",
                state="complete",
                expanded=False,
            )

        st.toast(
            f"Indexed {count} chunks from {len(new_docs)} file(s)",
            icon=":material/check_circle:",
        )

    except Exception:
        st.error(
            "Indexing failed. Please verify your PDF files and Sarvam AI API key, then try again.",
            icon=":material/error:",
        )


def _export_chat_md(messages: list) -> str:
    lines = ["# StudyRAG — Chat Export\n\n"]
    for msg in messages:
        role_label = "**You**" if msg["role"] == "user" else "**StudyRAG**"
        lines.append(f"---\n\n### {role_label}\n\n{msg['content']}\n\n")
        if msg.get("sources"):
            lines.append("*Sources:*\n")
            for s in msg["sources"]:
                lines.append(
                    f"- `{s['source_name']}` · Page {s['page_num']} · Score {s['score']:.2f}\n"
                )
            lines.append("\n")
    return "".join(lines)
