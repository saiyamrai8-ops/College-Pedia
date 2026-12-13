"""
Academic Study Assistant Layer
Specialized prompt workflows for College Semester Exam Preparation:
- Strategic Study Planning (Syllabus weightage-based)
- Deep Concept Explanations & Summaries
- University-style Mock Exam Questions & Model Answers
- High-Yield Quick Revision Cheat Sheets
"""

from typing import Dict, Any, Optional
from rag_engine import CollegeRAGEngine


class AcademicStudyAssistant:
    def __init__(self, rag_engine: CollegeRAGEngine):
        self.rag = rag_engine

    def generate_study_plan(
        self,
        exam_name: str,
        days_remaining: int,
        daily_hours: float,
        focus_areas: Optional[str] = None
    ) -> str:
        """
        Creates a prioritized, day-by-day exam preparation strategy
        based on the uploaded semester syllabus.
        """
        # Retrieve syllabus structure and units
        query = f"course syllabus units modules topics weightage {focus_areas or ''}"
        contexts = self.rag.query(query, n_results=6, doc_type_filter="syllabus")
        if not contexts:
            # Fall back to any context if syllabus tag wasn't set
            contexts = self.rag.query(query, n_results=6)

        prompt = f"""Generate a high-yield, realistic Day-by-Day Exam Preparation Strategy for the upcoming exam: '{exam_name}'.
Time Available: {days_remaining} days.
Daily Study Capacity: {daily_hours} hours/day.
Student Specific Focus/Weak Areas: {focus_areas if focus_areas else 'All syllabus units equally, prioritize high-yield modules'}.

Please format your response into clear sections:
1. 📊 **Syllabus Overview & Module Priority**: Categorize units into High-Yield (Must Master), Medium-Yield, and Quick-Win revision topics based on the syllabus.
2. 🗓️ **Day-by-Day Roadmap**:
   - Provide a breakdown for each day (e.g. Day 1, Day 2...).
   - Specify target modules, topics to cover, and dedicated practice/problem-solving time.
   - Allocate the final 20% of days strictly for mock testing, formula recall, and weak-area revision.
3. ⚡ **Exam-Day Survival Tips**: 3 critical things to remember based on this course's specific subject matter.
"""
        system_instruction = "You are a master academic strategist helping university students score top grades through structured preparation."
        return self.rag.generate_response(prompt, contexts, system_instruction=system_instruction)

    def explain_concept(self, topic: str, target_audience: str = "college undergraduate") -> str:
        """
        Explains a syllabus topic using retrieved lecture notes and textbook context.
        """
        query = f"concept definition explanation example algorithm theorem {topic}"
        contexts = self.rag.query(query, n_results=5)

        prompt = f"""Explain the topic '{topic}' based on the course materials provided.
Target Audience: {target_audience}

Format the explanation with:
1. 💡 **Intuitive High-Level Idea**: Simple 2-sentence analogy or real-world example.
2. 📖 **Rigorous Definition & Technical Breakdown**: Detailed theoretical explanation, key formulas, or algorithms.
3. ⚠️ **Common Exam Pitfalls**: Mistakes students frequently make in exams when answering questions on this topic.
4. 📝 **Key Summary / Formula Box**: Bullet points of essential definitions/equations to write for full marks.
"""
        return self.rag.generate_response(prompt, contexts)

    def generate_mock_questions(self, topic_or_unit: str, num_questions: int = 5) -> str:
        """
        Generates university-style exam questions with complete model answers.
        """
        query = f"important questions exam problems derivation {topic_or_unit}"
        contexts = self.rag.query(query, n_results=6)

        prompt = f"""Generate {num_questions} university exam-style questions for the unit/topic: '{topic_or_unit}'.

Include:
- 2 Short-Answer Questions (typically 2-3 marks: definitions, direct distinctions, small formulas).
- 2 Long-Answer / Analytical Questions (typically 5-10 marks: derivations, algorithms, deep comparisons, or numerical problems).
- 1 Applied / Scenario-based Question.

For EACH question, provide:
- The question text and recommended mark value.
- A **Model Answer** formatted so a student knows exactly what keywords and steps examiners award marks for.
"""
        system_instruction = "You are a university professor designing a rigorous end-semester examination paper."
        return self.rag.generate_response(prompt, contexts, system_instruction=system_instruction)

    def generate_cheat_sheet(self, unit_name: str) -> str:
        """
        Generates an ultra-condensed high-yield revision cheat sheet for quick review.
        """
        query = f"summary key formulas definitions laws theorems {unit_name}"
        contexts = self.rag.query(query, n_results=6)

        prompt = f"""Create an ultra-compact Last-Minute Revision Cheat Sheet for: '{unit_name}'.

Include:
1. 📌 **Essential Definitions & Core Terminology** (concise 1-liners).
2. 📐 **All Crucial Formulas, Laws, & Theorems** (with symbol explanations).
3. 🔄 **Step-by-Step Procedures / Algorithms** (summarized in minimal bullet points).
4. ⭐ **Must-Know Diagram Descriptions / Charts** to draw in the exam.
"""
        return self.rag.generate_response(prompt, contexts)
