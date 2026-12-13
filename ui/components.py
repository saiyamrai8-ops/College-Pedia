"""
Reusable HTML components and CSS loader for StudyRAG.
All visual styling lives in assets/styles.css; icons use inline Lucide SVGs
(no emojis).
"""

import html
from pathlib import Path
import streamlit as st

# ── Inline Lucide SVG Icons ───────────────────────────────────────────────────
ICON_GRAD_CAP = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" '
    'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
    'stroke-linejoin="round" aria-hidden="true">'
    '<path d="M22 10v6M2 10l10-5 10 5-10 5z"/>'
    '<path d="M6 12v5c3 3 9 3 12 0v-5"/>'
    '</svg>'
)

ICON_SPARKLES = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="13" height="13" viewBox="0 0 24 24" '
    'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
    'stroke-linejoin="round" aria-hidden="true">'
    '<path d="M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z"/>'
    '</svg>'
)

ICON_CHECK = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" '
    'fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" '
    'stroke-linejoin="round" aria-hidden="true">'
    '<polyline points="20 6 9 17 4 12"/>'
    '</svg>'
)

ICON_FILE_TEXT = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="13" height="13" viewBox="0 0 24 24" '
    'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
    'stroke-linejoin="round" aria-hidden="true">'
    '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/>'
    '<path d="M14 2v4a2 2 0 0 0 2 2h4"/>'
    '</svg>'
)

ICON_ALERT = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" '
    'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
    'stroke-linejoin="round" aria-hidden="true">'
    '<circle cx="12" cy="12" r="10"/>'
    '<line x1="12" y1="8" x2="12" y2="12"/>'
    '<line x1="12" y1="16" x2="12.01" y2="16"/>'
    '</svg>'
)


# ── CSS Loader ────────────────────────────────────────────────────────────────

def load_css(css_path: str | Path | None = None) -> None:
    """Load assets/styles.css once and inject it into the Streamlit page."""
    if css_path is None:
        css_path = Path(__file__).resolve().parent.parent / "assets" / "styles.css"
    else:
        css_path = Path(css_path)

    css_text = css_path.read_text(encoding="utf-8")
    st.markdown(f"<style>{css_text}</style>", unsafe_allow_html=True)


# ── Sidebar Snippets ──────────────────────────────────────────────────────────

def render_sidebar_brand() -> None:
    """Compact left-aligned brand mark with graduation cap SVG."""
    st.markdown(
        f"""
        <div class="sr-brand">
            <div class="sr-brand-mark">{ICON_GRAD_CAP}</div>
            <div class="sr-brand-text">
                <span class="sr-brand-name">StudyRAG</span>
                <span class="sr-brand-tag">AI-powered exam prep</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_label(label: str) -> None:
    """Small uppercase sidebar section heading."""
    st.markdown(
        f'<div class="sr-section-label">{html.escape(label)}</div>',
        unsafe_allow_html=True,
    )


def render_api_key_header(has_key: bool) -> None:
    """Card header with Sarvam AI API Key title and Key added / No key status pill."""
    pill_cls = "sr-pill-success" if has_key else "sr-pill-empty"
    pill_text = "Key added" if has_key else "No key"
    st.markdown(
        f"""
        <div class="sr-api-header">
            <span class="sr-api-title">Sarvam AI API Key</span>
            <span class="sr-pill {pill_cls}">
                <span class="sr-pill-dot"></span>
                {pill_text}
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _format_size(num_bytes: int) -> str:
    if num_bytes < 1024:
        return f"{num_bytes} B"
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.0f} KB"
    return f"{num_bytes / (1024 * 1024):.1f} MB"


def render_uploaded_file_chips(files: list) -> None:
    """Render uploaded Streamlit files as compact name + size chips."""
    if not files:
        return
    chips_html = []
    for f in files:
        name = html.escape(getattr(f, "name", "document.pdf"))
        size = _format_size(getattr(f, "size", 0))
        chips_html.append(
            f'<span class="sr-file-chip" title="{name}">'
            f'{ICON_FILE_TEXT}'
            f'<span class="sr-file-chip-name">{name}</span>'
            f'<span class="sr-file-chip-size">{size}</span>'
            f'</span>'
        )
    st.markdown(
        f'<div class="sr-file-chips">{"".join(chips_html)}</div>',
        unsafe_allow_html=True,
    )


def render_indexed_doc_row(doc: dict) -> None:
    """Render one indexed file entry inside the sidebar list."""
    name = html.escape(doc.get("name", "document.pdf"))
    chunks = doc.get("chunks", 0)
    doc_type = "Syllabus" if doc.get("type") == "syllabus" else "Notes"
    st.markdown(
        f"""
        <div class="sr-indexed-item" title="{name}">
            <span class="sr-indexed-name">{name}</span>
            <span class="sr-indexed-meta">{chunks} chunks · {doc_type}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ── Main Area Snippets ────────────────────────────────────────────────────────

def render_hero() -> None:
    """Centered welcome hero with pill badge, title, and bounded subtitle."""
    st.markdown(
        f"""
        <div class="sr-hero">
            <div class="sr-hero-badge">
                {ICON_SPARKLES}
                <span>Syllabus-Grounded Study Assistant</span>
            </div>
            <h1 class="sr-hero-title">StudyRAG</h1>
            <p class="sr-hero-subtitle">
                Upload your syllabus and lecture notes, then ask anything.
                Every answer is grounded in your documents with page-level citations.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_stepper(has_uploads: bool, is_indexed: bool) -> None:
    """Light 3-step progress bar: done (check), current (accent ring), or upcoming."""
    if is_indexed:
        states = ("done", "done", "current")
    elif has_uploads:
        states = ("done", "current", "upcoming")
    else:
        states = ("current", "upcoming", "upcoming")

    steps = [
        ("1", "Upload PDFs", "Add syllabus or lecture notes"),
        ("2", "Index materials", "Build searchable embeddings"),
        ("3", "Ask anything", "Chat with page citations"),
    ]

    items_html = []
    for (num, title, desc), state in zip(steps, states):
        circle_content = ICON_CHECK if state == "done" else num
        items_html.append(
            f'<div class="sr-step sr-step-{state}">'
            f'  <div class="sr-step-circle">{circle_content}</div>'
            f'  <div class="sr-step-body">'
            f'    <div class="sr-step-title">{title}</div>'
            f'    <div class="sr-step-desc">{desc}</div>'
            f'  </div>'
            f'</div>'
        )

    st.markdown(
        f'<div class="sr-stepper">{"".join(items_html)}</div>',
        unsafe_allow_html=True,
    )


def render_banner(message: str, variant: str = "warn") -> None:
    """Styled empty/error notice matching the dark design system."""
    cls = "sr-banner-info" if variant == "info" else "sr-banner-warn"
    st.markdown(
        f'<div class="sr-banner {cls}">{ICON_ALERT}<span>{html.escape(message)}</span></div>',
        unsafe_allow_html=True,
    )


def render_source_chips(source: dict, index: int) -> None:
    """Render file, page, type, and similarity score chips plus excerpt for one citation."""
    score = float(source.get("score", 0.0))
    if score >= 0.70:
        score_cls = "sr-chip-score-high"
        score_label = "High"
    elif score >= 0.45:
        score_cls = "sr-chip-score-mid"
        score_label = "Mid"
    else:
        score_cls = "sr-chip-score-low"
        score_label = "Low"

    doc_type = "Syllabus" if source.get("doc_type") == "syllabus" else "Notes"
    src_name = html.escape(str(source.get("source_name", "Unknown")))
    page_num = html.escape(str(source.get("page_num", 1)))
    raw_text = str(source.get("text", ""))
    excerpt = html.escape(raw_text[:400] + ("…" if len(raw_text) > 400 else ""))

    st.markdown(
        f"""
        <div class="sr-source-row">
            <span class="sr-chip sr-chip-file">{ICON_FILE_TEXT} #{index} {src_name}</span>
            <span class="sr-chip">Page {page_num}</span>
            <span class="sr-chip">{doc_type}</span>
            <span class="sr-chip {score_cls}">{score:.0%} · {score_label}</span>
        </div>
        <div class="sr-source-excerpt">{excerpt}</div>
        """,
        unsafe_allow_html=True,
    )
