"""
RAG Engine for College Syllabus and Exam Preparation
Manages embeddings, vector storage in ChromaDB, and context-grounded generation.
Powered by Sarvam AI:
  - Embeddings : embeddinggemma-2  (via OpenAI-compatible endpoint)
  - Generation : sarvam-m          (fast, no reasoning overhead)
"""

import os
from typing import List, Dict, Any, Optional, Iterator
import chromadb
from document_processor import DocumentChunk

from openai import OpenAI          # used only for Sarvam embeddings endpoint
from sarvamai import SarvamAI      # used for Sarvam chat completions


class CollegeRAGEngine:
    def __init__(self, api_key: Optional[str] = None, persist_dir: str = "./chroma_db"):
        self.api_key = api_key or os.getenv("SARVAM_API_KEY", "")
        self.persist_dir = persist_dir

        # Sarvam model identifiers
        # sarvam-105b-conversations: chat-optimised variant; outputs content directly
        # without spending all tokens on internal reasoning like sarvam-105b does.
        self.embedding_model = "embeddinggemma-2"
        self.generation_model = "sarvam-105b-conversations"

        # Initialize ChromaDB
        self.chroma_client = chromadb.PersistentClient(path=self.persist_dir)
        self.collection = self.chroma_client.get_or_create_collection(
            name="college_materials",
            metadata={"hnsw:space": "cosine"},
            embedding_function=None
        )

        # Tracks last call metadata
        self.last_finish_reason: Optional[str] = None

        self._init_sarvam_clients()

    def _init_sarvam_clients(self):
        """Initialize Sarvam AI clients for embeddings and chat."""
        if not self.api_key:
            self.embed_client = None
            self.chat_client = None
            return

        # OpenAI-compatible client for Sarvam embeddings
        self.embed_client = OpenAI(
            api_key=self.api_key,
            base_url="https://api.sarvam.ai/v2",
        )

        # Official Sarvam SDK client for chat completions
        self.chat_client = SarvamAI(api_subscription_key=self.api_key)

    def update_api_key(self, api_key: str):
        """Update API key at runtime (e.g. from Streamlit UI)."""
        self.api_key = api_key
        self._init_sarvam_clients()

    def get_embedding(self, text: str) -> List[float]:
        """Generate a 768-dim embedding vector using Sarvam embeddinggemma-2."""
        if not self.api_key or self.embed_client is None:
            raise ValueError("SARVAM_API_KEY is required to generate embeddings.")

        response = self.embed_client.embeddings.create(
            model=self.embedding_model,
            input=[text],
        )
        return response.data[0].embedding

    def add_chunks(self, chunks: List[DocumentChunk], batch_size: int = 15):
        """Embed and upsert document chunks into ChromaDB."""
        if not chunks:
            return 0

        total_added = 0
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]
            ids = [c.chunk_id for c in batch]
            documents = [c.text for c in batch]
            metadatas = [
                {
                    "source_name": c.source_name,
                    "doc_type": c.doc_type,
                    "page_num": c.page_num,
                }
                for c in batch
            ]

            embeddings = [self.get_embedding(doc) for doc in documents]

            self.collection.upsert(
                ids=ids,
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas
            )
            total_added += len(batch)

        return total_added

    def query(
        self,
        query_text: str,
        n_results: int = 5,
        doc_type_filter: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Retrieve most relevant chunks for a given query."""
        if self.collection.count() == 0:
            return []

        query_embedding = self.get_embedding(query_text)

        where_clause = None
        if doc_type_filter:
            where_clause = {"doc_type": doc_type_filter}

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(n_results, self.collection.count()),
            where=where_clause
        )

        retrieved: List[Dict[str, Any]] = []
        if results and "documents" in results and results["documents"]:
            docs = results["documents"][0]
            metas = results["metadatas"][0] if "metadatas" in results else [{}] * len(docs)
            distances = results["distances"][0] if "distances" in results else [0.0] * len(docs)

            for doc, meta, dist in zip(docs, metas, distances):
                retrieved.append({
                    "text": doc,
                    "source_name": meta.get("source_name", "Unknown"),
                    "doc_type": meta.get("doc_type", "General"),
                    "page_num": meta.get("page_num", 1),
                    "score": 1.0 - dist
                })

        return retrieved

    def _build_messages(
        self,
        prompt: str,
        retrieved_contexts: List[Dict[str, Any]],
        system_instruction: Optional[str] = None,
    ) -> List[Dict[str, str]]:
        """Build the messages list for the chat API."""
        context_str = ""
        for idx, item in enumerate(retrieved_contexts, 1):
            source = item['source_name']
            page = item['page_num']
            doc_type = item.get('doc_type', 'doc')
            context_str += f"\n--- [Source #{idx}: {source} | Type: {doc_type} | Page {page}] ---\n"
            context_str += item['text'] + "\n"

        full_prompt = f"""You are an expert College Academic Advisor, Professor, and Exam Preparation Strategist.
Use ONLY the provided course syllabus, lecture notes, and reference materials below to answer the student's request.

Retrieved Course Context:
{context_str if context_str else "No specific documents found. Use general academic best practices but clearly state that no reference material was matched."}

Student Query/Goal:
{prompt}

Instructions:
1. Ground your answer in the provided syllabus and notes.
2. If citing specific topics, units, or modules, explicitly reference the source and page number from the context headers.
3. For preparation strategies, provide structured, realistic timelines and highlight high-weightage topics.
4. For conceptual explanations, make them crystal clear with definitions, key points, and examples.
5. If the context does not contain the answer, acknowledge what is missing rather than inventing facts.
"""

        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": full_prompt})
        return messages

    def generate_response(
        self,
        prompt: str,
        retrieved_contexts: List[Dict[str, Any]],
        system_instruction: Optional[str] = None,
        max_tokens: int = 4096,
        temperature: float = 0.4,
    ) -> str:
        """Generate a grounded response. Returns response text as string."""
        if not self.api_key or self.chat_client is None:
            return "Please provide a valid Sarvam API Key to generate responses."

        messages = self._build_messages(prompt, retrieved_contexts, system_instruction)

        try:
            response = self.chat_client.chat.completions(
                model=self.generation_model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            choice = response.choices[0]
            self.last_finish_reason = getattr(choice, "finish_reason", None)

            text = choice.message.content
            if text is None:
                text = getattr(choice.message, "reasoning_content", None)
            if text is None:
                text = f"⚠️ The model returned no content. finish_reason=`{self.last_finish_reason}`"
            return text

        except Exception as e:
            self.last_finish_reason = "error"
            return f"❌ Generation error: {e}"

    def generate_response_stream(
        self,
        prompt: str,
        retrieved_contexts: List[Dict[str, Any]],
        system_instruction: Optional[str] = None,
        max_tokens: int = 4096,
        temperature: float = 0.4,
    ) -> Iterator[str]:
        """Stream response tokens. Yields str chunks for use with st.write_stream."""
        if not self.api_key or self.chat_client is None:
            yield "Please provide a valid Sarvam API Key to generate responses."
            return

        messages = self._build_messages(prompt, retrieved_contexts, system_instruction)

        try:
            stream = self.chat_client.chat.completions(
                model=self.generation_model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True,
            )
            self.last_finish_reason = None
            for chunk in stream:
                if chunk.choices:
                    delta = chunk.choices[0].delta
                    finish = getattr(chunk.choices[0], "finish_reason", None)
                    if finish:
                        self.last_finish_reason = finish
                    content = getattr(delta, "content", None)
                    if content:
                        yield content

        except Exception as e:
            self.last_finish_reason = "error"
            yield f"\n\n❌ Streaming error: {e}"

    def clear_database(self):
        """Reset the vector database."""
        self.chroma_client.delete_collection("college_materials")
        self.collection = self.chroma_client.get_or_create_collection(
            name="college_materials",
            metadata={"hnsw:space": "cosine"},
            embedding_function=None
        )
