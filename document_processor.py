"""
Document Processor for College RAG Assistant
Handles PDF extraction, intelligent text chunking, and metadata tagging.
"""

import io
from typing import List, Dict, Any
from pypdf import PdfReader


class DocumentChunk:
    def __init__(self, text: str, source_name: str, doc_type: str, page_num: int, chunk_id: str):
        self.text = text
        self.source_name = source_name
        self.doc_type = doc_type  # 'syllabus' or 'study_material'
        self.page_num = page_num
        self.chunk_id = chunk_id

    def to_dict(self) -> Dict[str, Any]:
        return {
            "text": self.text,
            "source_name": self.source_name,
            "doc_type": self.doc_type,
            "page_num": self.page_num,
            "chunk_id": self.chunk_id,
        }


class DocumentProcessor:
    def __init__(self, chunk_size: int = 900, chunk_overlap: int = 150):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def extract_text_from_pdf_stream(self, file_stream: io.BytesIO, source_name: str, doc_type: str = "study_material") -> List[DocumentChunk]:
        """Extract text page by page from a file stream (e.g., Streamlit upload)."""
        reader = PdfReader(file_stream)
        chunks: List[DocumentChunk] = []

        for page_idx, page in enumerate(reader.pages):
            page_text = page.extract_text() or ""
            page_text = self._clean_text(page_text)
            if not page_text.strip():
                continue

            page_chunks = self._chunk_text(
                text=page_text,
                source_name=source_name,
                doc_type=doc_type,
                page_num=page_idx + 1
            )
            chunks.extend(page_chunks)

        return chunks

    def extract_text_from_pdf_path(self, file_path: str, doc_type: str = "study_material") -> List[DocumentChunk]:
        """Extract text page by page from a local PDF file path."""
        with open(file_path, "rb") as f:
            return self.extract_text_from_pdf_stream(f, source_name=file_path, doc_type=doc_type)

    def extract_text_from_raw_string(self, text: str, source_name: str = "raw_input", doc_type: str = "syllabus") -> List[DocumentChunk]:
        """Extract chunks directly from raw text string (e.g. pasted syllabus)."""
        cleaned = self._clean_text(text)
        return self._chunk_text(cleaned, source_name=source_name, doc_type=doc_type, page_num=1)

    def _clean_text(self, text: str) -> str:
        """Remove excessive newlines, control characters, and normalize spaces."""
        lines = [line.strip() for line in text.splitlines()]
        cleaned = " ".join([l for l in lines if l])
        return cleaned

    def _chunk_text(self, text: str, source_name: str, doc_type: str, page_num: int) -> List[DocumentChunk]:
        """Split text into overlapping chunks for embedding."""
        chunks: List[DocumentChunk] = []
        if not text:
            return chunks

        start = 0
        chunk_idx = 0
        total_len = len(text)

        while start < total_len:
            end = start + self.chunk_size

            # If not at the end of text, try to break at a sentence or word boundary
            if end < total_len:
                # Look for sentence end (. or \n or ?) in the last 100 characters
                search_region = text[max(start, end - 100):end]
                punct_pos = max(
                    search_region.rfind(". "),
                    search_region.rfind(".\n"),
                    search_region.rfind("? "),
                    search_region.rfind("! "),
                    search_region.rfind("; ")
                )
                if punct_pos != -1:
                    end = max(start, end - 100) + punct_pos + 1
                else:
                    # Otherwise fall back to a space boundary
                    space_pos = search_region.rfind(" ")
                    if space_pos != -1:
                        end = max(start, end - 100) + space_pos

            chunk_text = text[start:end].strip()
            if chunk_text:
                chunk_id = f"{source_name}_p{page_num}_c{chunk_idx}"
                chunks.append(DocumentChunk(
                    text=chunk_text,
                    source_name=source_name,
                    doc_type=doc_type,
                    page_num=page_num,
                    chunk_id=chunk_id
                ))
                chunk_idx += 1

            # Advance with overlap
            start = end - self.chunk_overlap
            if start >= total_len or start < 0 or (end >= total_len):
                break

        return chunks
