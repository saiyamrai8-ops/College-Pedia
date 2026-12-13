"""
College RAG Assistant - Command Line Interface (CLI)
Allows ingesting PDFs/text and asking questions or generating study strategies directly from terminal.
"""

import sys
import os
import argparse
from dotenv import load_dotenv

load_dotenv()

from document_processor import DocumentProcessor
from rag_engine import CollegeRAGEngine
from study_assistant import AcademicStudyAssistant


def main():
    parser = argparse.ArgumentParser(description="College Semester RAG Assistant CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Ingest command
    ingest_parser = subparsers.add_parser("ingest", help="Ingest a PDF or text file into the vector database")
    ingest_parser.add_argument("--file", required=True, help="Path to PDF or TXT file")
    ingest_parser.add_argument("--type", choices=["syllabus", "study_material"], default="study_material", help="Type of document")

    # Query command
    query_parser = subparsers.add_parser("query", help="Ask a question grounded in the course materials")
    query_parser.add_argument("question", help="Question to ask")
    query_parser.add_argument("--type-filter", choices=["syllabus", "study_material"], default=None, help="Filter by document type")

    # Plan command
    plan_parser = subparsers.add_parser("plan", help="Generate an exam preparation strategy")
    plan_parser.add_argument("--exam", default="End Semester Exam", help="Name of the exam")
    plan_parser.add_argument("--days", type=int, default=7, help="Days remaining")
    plan_parser.add_argument("--hours", type=float, default=4.0, help="Daily study hours")
    plan_parser.add_argument("--focus", default="", help="Specific weak units/topics to prioritize")

    # Explain command
    explain_parser = subparsers.add_parser("explain", help="Explain a concept from the course")
    explain_parser.add_argument("topic", help="Topic or concept to explain")

    # Mock questions command
    mock_parser = subparsers.add_parser("mock", help="Generate university-style exam questions")
    mock_parser.add_argument("unit", help="Unit or module name")
    mock_parser.add_argument("--count", type=int, default=5, help="Number of questions")

    args = parser.parse_args()

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("\n[!] Error: GEMINI_API_KEY environment variable is not set.")
        print("    Please set it in your .env file or environment:")
        print("    set GEMINI_API_KEY=your_key_here\n")
        sys.exit(1)

    rag = CollegeRAGEngine(api_key=api_key)
    processor = DocumentProcessor()
    assistant = AcademicStudyAssistant(rag)

    if args.command == "ingest":
        file_path = args.file
        if not os.path.exists(file_path):
            print(f"[!] File not found: {file_path}")
            return

        print(f"[*] Processing {file_path} as {args.type}...")
        if file_path.lower().endswith(".pdf"):
            chunks = processor.extract_text_from_pdf_path(file_path, doc_type=args.type)
        else:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            chunks = processor.extract_text_from_raw_string(content, source_name=os.path.basename(file_path), doc_type=args.type)

        added = rag.add_chunks(chunks)
        print(f"[✓] Successfully indexed {added} chunks into ChromaDB!")

    elif args.command == "query":
        print(f"\n[*] Searching for: '{args.question}'...")
        contexts = rag.query(args.question, n_results=5, doc_type_filter=args.type_filter)
        answer = rag.generate_response(args.question, contexts)
        print("\n" + "=" * 60)
        print("ANSWER:")
        print("=" * 60)
        print(answer)
        if contexts:
            print("\n" + "-" * 60)
            print("SOURCES CITED:")
            for c in contexts:
                print(f" - {c['source_name']} (Page {c['page_num']}, Type: {c['doc_type']})")

    elif args.command == "plan":
        print(f"\n[*] Generating strategy for {args.exam} ({args.days} days, {args.hours} hrs/day)...")
        plan = assistant.generate_study_plan(
            exam_name=args.exam,
            days_remaining=args.days,
            daily_hours=args.hours,
            focus_areas=args.focus
        )
        print("\n" + "=" * 60)
        print("EXAM PREPARATION STRATEGY:")
        print("=" * 60)
        print(plan)

    elif args.command == "explain":
        print(f"\n[*] Explaining topic: '{args.topic}'...")
        exp = assistant.explain_concept(args.topic)
        print("\n" + "=" * 60)
        print("CONCEPT EXPLANATION:")
        print("=" * 60)
        print(exp)

    elif args.command == "mock":
        print(f"\n[*] Generating mock exam questions for: '{args.unit}'...")
        questions = assistant.generate_mock_questions(args.unit, num_questions=args.count)
        print("\n" + "=" * 60)
        print("MOCK EXAM QUESTIONS & MODEL ANSWERS:")
        print("=" * 60)
        print(questions)

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
