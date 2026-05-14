import json
import asyncio
from typing import List, Dict, Any, Optional
from app.utils.llm_client import llm_client
from app.models import IntentAnalysis, UserAnswer, FinalPrompt

class ZenithService:
    async def ensemble_synthesis(self, intent: IntentAnalysis, answers: Dict[str, UserAnswer], target_engine: str) -> str:
        """
        Feature 3: Multi-Model Ensemble Synthesis.
        Adds small delays to avoid 429 Rate Limits.
        """
        perspectives = ["Structured & Analytical", "Creative & Expansive", "Strictly Technical & Concise"]
        results = []
        
        for p in perspectives:
            prompt = f"Perspective: {p}. Create a prompt for: {intent.summary}. Answers: {str(answers)}"
            res = await llm_client.generate_text(prompt)
            results.append(res)
            await asyncio.sleep(2) # Avoid RPM limit

        merge_prompt = f"""
        Act as a Master Prompt Architect. 
        Merge the following three prompt perspectives into one 'Super Prompt'.
        Optimize for {target_engine}.

        P1: {results[0]}
        P2: {results[1]}
        P3: {results[2]}
        """
        return await llm_client.generate_text(merge_prompt)

    async def self_correct_prompt(self, prompt_text: str, intent: IntentAnalysis) -> Dict[str, Any]:
        """
        Feature 1: Recursive Self-Correction.
        """
        await asyncio.sleep(2) # Rate limit protection
        test_prompt = f"""
        Act as an LLM User and Critic. 
        Evaluate this prompt for "{intent.summary}":
        ---
        {prompt_text}
        ---
        Identify flaws and provide the REFINED prompt in JSON.
        {{ "simulation_critique": "...", "refined_prompt": "...", "improvement_made": true }}
        """
        return await llm_client.generate_json(test_prompt)

zenith_service = ZenithService()
