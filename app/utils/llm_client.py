import os
import json
import asyncio
import google.generativeai as genai
from typing import Any, Dict, Optional

class LLMClient:
    def __init__(self):
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment")
        genai.configure(api_key=api_key)
        # Using the model that worked in Phase 1
        self.model = genai.GenerativeModel('models/gemini-flash-latest')

    async def generate_json(self, prompt: str, retry_count: int = 3) -> Dict[str, Any]:
        """Generates a JSON response with automatic retry for rate limits."""
        for i in range(retry_count):
            try:
                response = self.model.generate_content(
                    f"{prompt}\n\nIMPORTANT: Return ONLY valid JSON. No markdown backticks, no preamble.",
                    generation_config={"response_mime_type": "application/json"}
                )
                try:
                    return json.loads(response.text)
                except json.JSONDecodeError:
                    cleaned_text = response.text.replace("```json", "").replace("```", "").strip()
                    return json.loads(cleaned_text)
            except Exception as e:
                if "429" in str(e) and i < retry_count - 1:
                    await asyncio.sleep(15 * (i + 1))
                    continue
                raise e

    async def generate_text(self, prompt: str, retry_count: int = 3) -> str:
        """Generates plain text response with automatic retry."""
        for i in range(retry_count):
            try:
                response = self.model.generate_content(prompt)
                return response.text
            except Exception as e:
                if "429" in str(e) and i < retry_count - 1:
                    await asyncio.sleep(15 * (i + 1))
                    continue
                raise e

llm_client = LLMClient()
