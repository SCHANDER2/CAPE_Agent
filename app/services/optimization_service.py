from typing import Dict, Any, List
from app.utils.llm_client import llm_client

class OptimizationService:
    async def generate_api_payload(self, prompt_text: str, engine: str, hyperparameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generates the exact API request body for common LLM providers.
        """
        payloads = {}
        
        if engine.lower() in ["openai", "chatgpt"]:
            payloads["openai"] = {
                "model": "gpt-4-turbo",
                "messages": [
                    {"role": "system", "content": "You are a helpful assistant specialized based on the following instructions."},
                    {"role": "user", "content": prompt_text}
                ],
                "temperature": hyperparameters.get("temperature", 0.7),
                "top_p": hyperparameters.get("top_p", 1.0),
                "max_tokens": hyperparameters.get("max_tokens", 2000)
            }
        
        elif engine.lower() in ["anthropic", "claude"]:
            payloads["anthropic"] = {
                "model": "claude-3-5-sonnet-20240620",
                "max_tokens": hyperparameters.get("max_tokens", 2000),
                "messages": [
                    {"role": "user", "content": prompt_text}
                ],
                "temperature": hyperparameters.get("temperature", 0.7)
            }

        elif engine.lower() in ["google", "gemini"]:
            payloads["google"] = {
                "model": "gemini-1.5-pro",
                "contents": [{"parts": [{"text": prompt_text}]}],
                "generationConfig": {
                    "temperature": hyperparameters.get("temperature", 0.7),
                    "topP": hyperparameters.get("top_p", 1.0),
                    "maxOutputTokens": hyperparameters.get("max_tokens", 2000)
                }
            }

        return payloads

    async def orchestrate_multi_prompt(self, complex_intent: str) -> List[Dict[str, str]]:
        """
        Splits a massive task into a sequence of prompts.
        """
        prompt = f"""
        Act as a Workflow Architect. 
        The following task is too complex for a single prompt. 
        Break it down into a logical sequence (Chain/DAG) of prompts.
        Each step should depend on the output of the previous one.

        Complex Task: "{complex_intent}"

        Return JSON format:
        {{
            "steps": [
                {{ "step_number": 1, "goal": "string", "prompt_template": "string with {{INPUT}} placeholder" }}
            ]
        }}
        """
        data = await llm_client.generate_json(prompt)
        return data.get("steps", [])

optimization_service = OptimizationService()
