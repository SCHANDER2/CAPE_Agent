from typing import List
from app.utils.llm_client import llm_client
from app.models import Question, IntentAnalysis, Option

class QuestionnaireService:
    async def generate_questions(self, intent: IntentAnalysis, level: int, previous_answers: Optional[Dict[str, UserAnswer]] = None) -> List[Question]:
        level_descriptions = {
            1: "Core objectives, target audience, and primary outcome.",
            2: "Formatting, tone, length, and structural requirements.",
            3: "Advanced domain-specific constraints, technical details, and negative constraints (what to avoid)."
        }

        # Branching logic for Zenith (Feature 2)
        branching_context = ""
        if previous_answers:
            branching_context = "\nBased on previous answers, refine the next questions to dive deeper into specific choices made:\n"
            for q_id, ans in previous_answers.items():
                branching_context += f"- User chose {ans.selected_values} for Question {q_id}\n"

        prompt = f"""
        Generate 3-4 highly specific questions for a prompt engineering questionnaire.
        This is Level {level} of a hierarchical funnel.
        Focus on: {level_descriptions.get(level)}
        {branching_context}
        
        Domain: {intent.domain}
        Summary of intent: {intent.summary}
        Complexity: {intent.complexity}
        Suggested focus: {", ".join(intent.suggested_focus)}

        Each question should be either MCQ (Multiple Choice) or MSQ (Multiple Selection).
        Provide 3-5 clear options for each.
        Ensure every question is designed to minimize assumptions.

        Return JSON format:
        {{
            "questions": [
                {{
                    "id": "unique_id",
                    "question_text": "string",
                    "type": "MCQ" | "MSQ",
                    "options": [
                        {{ "label": "string", "description": "string", "value": "string" }}
                    ],
                    "allow_custom": true,
                    "level": {level}
                }}
            ]
        }}
        """
        data = await llm_client.generate_json(prompt)
        return [Question(**q) for q in data.get("questions", [])]

questionnaire_service = QuestionnaireService()
