from app.utils.llm_client import llm_client
from app.models import IntentAnalysis

class IntentService:
    async def analyze_intent(self, raw_text: str) -> IntentAnalysis:
        prompt = f"""
        Analyze the following raw user input for a prompt engineering task.
        Categorize it into a domain (e.g., Coding, Writing, Business, Data Science, Creative, General).
        Provide a concise summary of the core intent.
        Estimate the complexity based on the level of detail provided (beginner, intermediate, advanced).
        Suggest 3-5 focus areas for further clarification.

        Input: "{raw_text}"

        Return JSON format matching:
        {{
            "domain": "string",
            "summary": "string",
            "complexity": "string",
            "suggested_focus": ["string", "string", "string"]
        }}
        """
        data = await llm_client.generate_json(prompt)
        return IntentAnalysis(**data)

intent_service = IntentService()
