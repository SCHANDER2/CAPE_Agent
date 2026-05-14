import uuid
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import Response
from typing import Dict, List, Optional
from app.models import RawInput, IntentAnalysis, Question, UserAnswer, QuestionnaireSession, FinalPrompt
from app.services.intent_service import intent_service
from app.services.questionnaire_service import questionnaire_service
from app.services.synthesis_service import synthesis_service
from app.services.persona_service import persona_service
from app.services.profile_service import profile_service
from app.services.context_service import context_service
from app.services.conflict_service import conflict_service
from app.services.lint_service import lint_service
from app.services.optimization_service import optimization_service
from app.services.zenith_service import zenith_service
from app.utils.whatsapp_utils import handle_whatsapp_webhook

app = FastAPI(title="CAPE - Context-Aware Prompt Engineering Agent")

# In-memory storage for sessions (Phase 4 - Project Zenith)
sessions: Dict[str, QuestionnaireSession] = {}

@app.get("/personas")
async def list_personas():
    return await persona_service.get_all_personas()

@app.post("/whatsapp")
async def whatsapp_webhook(request: Request):
    twiml_response = await handle_whatsapp_webhook(request)
    return Response(content=twiml_response, media_type="application/xml")

@app.post("/analyze", response_model=QuestionnaireSession)
async def analyze_intake(raw_input: RawInput, username: str = "default_user", persona: Optional[str] = None, scan_dir: Optional[str] = None):
    intent = await intent_service.analyze_intent(raw_input.text)
    session_id = str(uuid.uuid4())
    
    local_context = None
    if scan_dir:
        local_context = await context_service.scan_local_context(scan_dir)
    
    questions = await questionnaire_service.generate_questions(intent, level=1)
    
    session = QuestionnaireSession(
        session_id=session_id,
        raw_input=raw_input.text,
        intent=intent,
        username=username,
        questions=questions,
        local_context=local_context,
        selected_persona=persona
    )
    sessions[session_id] = session
    return session

@app.post("/session/{session_id}/answers", response_model=QuestionnaireSession)
async def submit_answers(session_id: str, answers: List[UserAnswer]):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = sessions[session_id]
    for ans in answers:
        session.answers[ans.question_id] = ans
    
    if session.current_step < session.total_steps:
        session.current_step += 1
        # Feature 2: Non-Linear Dynamic Questioning
        new_questions = await questionnaire_service.generate_questions(
            session.intent, 
            level=session.current_step,
            previous_answers=session.answers
        )
        session.questions = new_questions
    else:
        session.questions = []
        
    return session

@app.post("/session/{session_id}/synthesize", response_model=FinalPrompt)
async def synthesize(session_id: str, target_engine: str = "ChatGPT", use_zenith: bool = True):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = sessions[session_id]
    
    # 1. Detect Conflicts & Fact-Check (Feature L & Feature 4)
    conflicts = await conflict_service.resolve_conflicts(session.answers)
    
    persona_data = None
    if session.selected_persona:
        persona_data = await persona_service.get_persona_details(session.selected_persona)
    
    persona_instructions = persona_data["instructions"] if persona_data else None

    # 2. Synthesis (Ensemble if Zenith enabled)
    if use_zenith:
        # Feature 3: Multi-Model Ensemble Synthesis
        prompt_text = await zenith_service.ensemble_synthesis(session.intent, session.answers, target_engine)
        
        # Feature 1: Recursive Self-Correction (Auto-Testing)
        correction = await zenith_service.self_correct_prompt(prompt_text, session.intent)
        if correction.get("improvement_made"):
            prompt_text = correction["refined_prompt"]
            
        result = await synthesis_service.generate_final_prompt(
            session.intent, 
            session.answers, 
            target_engine,
            persona_instructions=persona_instructions,
            local_context=session.local_context
        )
        result.prompt_text = prompt_text # Delivery of the Zenith-optimized prompt
    else:
        result = await synthesis_service.generate_final_prompt(
            session.intent, 
            session.answers, 
            target_engine,
            persona_instructions=persona_instructions,
            local_context=session.local_context
        )
    
    result.applied_persona = session.selected_persona
    result.conflicts_detected = conflicts

    # 3. Lint Audit (Feature E)
    result.lint_audit = await lint_service.lint_prompt(result.prompt_text)

    # 4. API Payload Generation (Feature M)
    result.api_payloads = await optimization_service.generate_api_payload(
        result.prompt_text, 
        target_engine, 
        result.suggested_hyperparameters
    )

    # 5. Multi-Prompt Orchestration (Feature J - If complex)
    if "orchestrate" in session.raw_input.lower() or session.intent.complexity == "advanced":
        result.multi_prompt_steps = await optimization_service.orchestrate_multi_prompt(session.raw_input)

    return result

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8008)
