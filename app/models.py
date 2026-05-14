from pydantic import BaseModel, Field
from typing import List, Optional, Union, Dict, Any

class RawInput(BaseModel):
    text: str
    input_type: str = "text" # "text" or "voice"

class IntentAnalysis(BaseModel):
    domain: str
    summary: str
    complexity: str # "beginner", "intermediate", "advanced"
    suggested_focus: List[str]

class Option(BaseModel):
    label: str
    description: str
    value: str

class Question(BaseModel):
    id: str
    question_text: str
    type: str # "MCQ", "MSQ", "text"
    options: Optional[List[Option]] = None
    allow_custom: bool = True
    level: int # 1, 2, 3 (hierarchy)

class UserAnswer(BaseModel):
    question_id: str
    selected_values: List[str]
    custom_answer: Optional[str] = None

class QuestionnaireSession(BaseModel):
    session_id: str
    raw_input: str
    intent: IntentAnalysis
    username: str = "default_user"
    current_step: int = 1
    total_steps: int = 3
    questions: List[Question] = []
    answers: Dict[str, UserAnswer] = {}
    local_context: Optional[str] = None
    selected_persona: Optional[str] = None

class FinalPrompt(BaseModel):
    prompt_text: str
    engine_optimized: str # "ChatGPT", "Claude", "Gemini", etc.
    confidence_score: int
    suggested_hyperparameters: Dict[str, Union[float, int, str]]
    applied_persona: Optional[str] = None
    lint_audit: Optional[Dict[str, Any]] = None
    api_payloads: Optional[Dict[str, Any]] = None
    multi_prompt_steps: Optional[List[Dict[str, Any]]] = None
    conflicts_detected: List[str] = []

FinalPrompt.model_rebuild()
