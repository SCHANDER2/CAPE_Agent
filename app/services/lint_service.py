from typing import Dict, Any
from app.utils.llm_client import llm_client

class LintService:
    async def lint_prompt(self, prompt_text: str) -> Dict[str, Any]:
        """
        Evaluates the quality of a generated prompt and suggests improvements.
        """
        prompt = f"""
        Act as a Prompt Quality Auditor. 
        Analyze the following prompt for:
        1. Clarity: Is the instruction unambiguous?
        2. Context: Does it provide enough background?
        3. Constraints: Are the rules clearly defined?
        4. Structure: Does it use formatting (XML, Markdown) effectively?

        Prompt to Audit:
        ---
        {prompt_text}
        ---

        Return JSON format:
        {{
            "score": integer (0-100),
            "findings": [
                {{ "category": "Clarity|Context|Constraints|Structure", "issue": "string", "suggestion": "string" }}
            ],
            "is_production_ready": boolean
        }}
        """
        return await llm_client.generate_json(prompt)

lint_service = LintService()
