from typing import List, Dict, Optional
from app.utils.llm_client import llm_client
from app.models import UserAnswer

class ConflictService:
    async def resolve_conflicts(self, answers: Dict[str, UserAnswer]) -> List[str]:
        """
        Detects logical conflicts in the user's questionnaire answers.
        Returns a list of conflict descriptions or an empty list if clean.
        """
        formatted_answers = ""
        for q_id, ans in answers.items():
            vals = ", ".join(ans.selected_values)
            custom = f" (Custom: {ans.custom_answer})" if ans.custom_answer else ""
            formatted_answers += f"- Question ID {q_id}: {vals}{custom}\n"

        prompt = f"""
        Act as a Fact-Checker and Logic Auditor.
        Analyze the following user constraints for an LLM prompt.
        
        Tasks:
        1. LOGICAL CONFLICTS: Look for contradictions (e.g. "Long" AND "Short").
        2. FACT-CHECKING: Identify hallucinated or impossible technical requests (e.g. "Use the React 19 built-in SQL database" or "Run Python in a browser without WebAssembly").

        User Selections:
        {formatted_answers}

        If you find conflicts or technical impossibilities, describe them clearly and suggest corrections.
        Return JSON format:
        {{
            "conflicts": ["string description of conflict/hallucination 1", "string description 2"]
        }}
        """
        data = await llm_client.generate_json(prompt)
        return data.get("conflicts", [])

conflict_service = ConflictService()
