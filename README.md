# 🎓 College Semester RAG & Exam Preparation Assistant

An intelligent Retrieval-Augmented Generation (RAG) system built specifically for college semester study, syllabus breakdown, and exam preparation.

Powered by **Google Gemini (LLM & Embeddings)**, **ChromaDB (Vector Store)**, and **Streamlit (Web Interface)**.

---

## 🌟 Key Capabilities

1. **📄 Multi-Document PDF Ingestion & Intelligent Categorization**:
   - Ingests **Syllabus / Course Outlines** and **Lecture Notes / Textbooks / Handouts**.
   - Maintains exact document metadata (file source, page numbers, unit tags).
   - Smart chunking with semantic boundaries and window overlap.

2. **🗓️ Personalized Exam Preparation Strategy**:
   - Analyzes course modules and syllabus weightage.
   - Calculates a day-by-day roadmap tailored to the days remaining and available study hours.
   - Prioritizes high-yield units and reserves revision buffer days.

3. **📚 Concept Explainer & Study Material**:
   - Translates dense textbook concepts into clear, student-friendly explanations.
   - Provides intuitive analogies, formal definitions, common exam pitfalls, and formula boxes.

4. **✍️ University Mock Questions & Model Answers**:
   - Generates realistic exam questions (2-mark short answers, 5-mark & 10-mark long answers).
   - Includes full model answers showing the exact keywords and steps examiners look for.

5. **⚡ Last-Minute Revision Cheat Sheets**:
   - Compact 1-page summary of core definitions, laws, equations, and diagrams.

6. **💬 Grounded Q&A with Citations**:
   - Answers specific course questions with exact source and page citations to prevent hallucinations.

---

## 🏗️ Architecture

```
                                 ┌─────────────────────────┐
                                 │  Uploaded College PDFs  │
                                 │ (Syllabus & Lecture Notes)│
                                 └────────────┬────────────┘
                                              │
                                     [pypdf Extraction]
                                              │
                                              ▼
                                 ┌─────────────────────────┐
                                 │   DocumentProcessor     │
                                 │  (Smart Overlap Chunks) │
                                 └────────────┬────────────┘
                                              │
                                    [text-embedding-004]
                                              │
                                              ▼
                                 ┌─────────────────────────┐
                                 │        ChromaDB         │
                                 │ (Vector Storage on Disk)│
                                 └────────────┬────────────┘
                                              │
                    ┌─────────────────────────┴─────────────────────────┐
                    │                                                   │
         [Semantic Vector Search]                             [Filtered Search]
                    │                                                   │
                    ▼                                                   ▼
       ┌─────────────────────────┐                         ┌─────────────────────────┐
       │   Relevant Chunks &     │                         │ AcademicStudyAssistant  │
       │    Source Citations     │                         │ (Planner, Mock, Notes)  │
       └────────────┬────────────┘                         └────────────┬────────────┘
                    │                                                   │
                    └─────────────────────────┬─────────────────────────┘
                                              │
                                    [Context + Prompts]
                                              │
                                              ▼
                                 ┌─────────────────────────┐
                                 │    Gemini 2.5 Flash     │
                                 └────────────┬────────────┘
                                              │
                                              ▼
                                 ┌─────────────────────────┐
                                 │   Streamlit Web UI /    │
                                 │       Terminal CLI      │
                                 └─────────────────────────┘
```

---

## 🚀 Quick Setup & Installation

### 1. Requirements
Ensure you have **Python 3.10+** installed on your system.
If Python is not installed yet on Windows:
```powershell
winget install Python.Python.3.11
```

### 2. Install Dependencies
Open PowerShell or your terminal in this directory (`college-rag-assistant`):
```powershell
pip install -r requirements.txt
```

### 3. Configure Gemini API Key
Create a `.env` file (or copy from `.env.example`):
```bash
GEMINI_API_KEY="your-api-key-here"
```
*(Get a free API key at [Google AI Studio](https://aistudio.google.com/app/apikey))*

---

## 🖥️ Running the Application

### Option A: Interactive Web UI (Streamlit)
Launch the web interface:
```powershell
streamlit run app.py
```
This opens `http://localhost:8501` in your browser. From here:
1. Enter your Gemini API key in the left sidebar (or let it load from `.env`).
2. Upload your **Semester Syllabus PDF** and **Lecture Notes / Textbooks**.
3. Click **"⚡ Index & Process Documents"**.
4. Use any of the 5 tabs: **Q&A**, **Exam Strategy**, **Concept Explainer**, **Mock Questions**, or **Cheat Sheet**.

---

### Option B: Command-Line Interface (CLI)

#### 1. Ingest Documents into Vector Store
```powershell
# Ingest syllabus
python cli_query.py ingest --file sample_data/sample_syllabus.txt --type syllabus

# Ingest lecture notes or textbook PDF
python cli_query.py ingest --file "path\to\lecture_notes.pdf" --type study_material
```

#### 2. Generate a Day-by-Day Exam Study Plan
```powershell
python cli_query.py plan --exam "Operating Systems End-Sem" --days 7 --hours 4
```

#### 3. Ask Questions with Source Citations
```powershell
python cli_query.py query "Explain Banker's Algorithm and its safe state condition"
```

#### 4. Explain Any Concept
```powershell
python cli_query.py explain "Translation Lookaside Buffer (TLB) hit ratio"
```

#### 5. Generate University Mock Exam Questions
```powershell
python cli_query.py mock "Unit 2 Process Management & CPU Scheduling" --count 5
```

---

## 📂 Project Directory Structure

```
college-rag-assistant/
├── app.py                   # Streamlit Web UI (5 academic tabs)
├── rag_engine.py            # Core RAG engine (ChromaDB + Gemini embeddings & generation)
├── document_processor.py    # PDF extraction, boundary-aware chunking, metadata
├── study_assistant.py       # Higher-level study planner, exam generator, explainer
├── cli_query.py             # Full-featured terminal interface
├── requirements.txt         # Python package dependencies
├── .env.example             # Environment variable template
├── README.md                # Documentation & guide
└── sample_data/             # Preloaded sample syllabus (CS301 OS) for immediate testing
    └── sample_syllabus.txt
```
