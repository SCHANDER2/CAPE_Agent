from typing import Dict, Any
from app.utils.llm_client import llm_client
from app.models import IntentAnalysis, UserAnswer, FinalPrompt

class SynthesisService:
    async def generate_final_prompt(
        self, 
        intent: IntentAnalysis, 
        answers: Dict[str, UserAnswer],
        target_engine: str = "ChatGPT",
        persona_instructions: Optional[str] = None,
        local_context: Optional[str] = None
    ) -> FinalPrompt:
        
        # Format the answers for the LLM
        formatted_answers = ""
        for q_id, ans in answers.items():
            vals = ", ".join(ans.selected_values)
            custom = f" (Custom: {ans.custom_answer})" if ans.custom_answer else ""
            formatted_answers += f"- Q: {q_id} | Answers: {vals}{custom}\n"

        persona_section = f"\n<persona>\n{persona_instructions}\n</persona>" if persona_instructions else ""
        context_section = f"\n<local_context>\n{local_context}\n</local_context>" if local_context else ""

        prompt = f"""
        Act as a World-Class Prompt Engineer. 
        Your task is to synthesize a high-performance prompt based on the following user intent and their specific choices from a questionnaire.{persona_section}{context_section}

        Domain: {intent.domain}
        Initial Intent: {intent.summary}
        Target Engine: {target_engine}

        User Selections:
        {formatted_answers}

        Requirements:
        1. Use expert techniques: XML tags for structure, Persona assignment, Negative constraints, and Few-shot placeholders if needed.
        2. Optimize specifically for {target_engine}.
        3. Evaluate your own creation and provide a confidence score (0-100).
        4. Suggest optimal API hyperparameters (temp, top_p, etc.).

        Return JSON format:
        {{
            "prompt_text": "string (the full synthesized prompt)",
            "engine_optimized": "{target_engine}",
            "confidence_score": integer,
            "suggested_hyperparameters": {{
                "temperature": float,
                "top_p": float,
                "max_tokens": integer,
                "presence_penalty": float
            }}
        }}
        """
        data = await llm_client.generate_json(prompt)
        return FinalPrompt(**data)

synthesis_service = SynthesisService()
