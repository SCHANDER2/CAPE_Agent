from typing import Dict, Optional, List
from app.models import QuestionnaireSession, UserAnswer, RawInput
from app.services.intent_service import intent_service
from app.services.questionnaire_service import questionnaire_service
from app.services.synthesis_service import synthesis_service
from app.services.zenith_service import zenith_service

# Mock memory for WhatsApp sessions (User Phone Number -> Session)
whatsapp_sessions: Dict[str, QuestionnaireSession] = {}

class WhatsAppService:
    async def handle_message(self, phone_number: str, message_text: str) -> str:
        """
        Main logic for handling sequential WhatsApp messages.
        """
        # 1. Check if user has an active session
        if phone_number not in whatsapp_sessions:
            # Start a new session
            intent = await intent_service.analyze_intent(message_text)
            questions = await questionnaire_service.generate_questions(intent, level=1)
            
            session = QuestionnaireSession(
                session_id=phone_number, # Using phone as ID for simplicity
                raw_input=message_text,
                intent=intent,
                username=phone_number,
                questions=questions
            )
            whatsapp_sessions[phone_number] = session
            
            return self._format_questions(session)

        # 2. Existing session: Process answer
        session = whatsapp_sessions[phone_number]
        
        # In a real app, we would parse which question they are answering.
        # For Phase 5, we assume they are answering the current batch of questions.
        # This is a simplified sequential handler.
        
        # Update current batch of answers
        # (Assuming comma separated or single response for now)
        current_q = session.questions[0] # Just handle one at a time for demo simplicity
        session.answers[current_q.id] = UserAnswer(
            question_id=current_q.id,
            selected_values=[message_text],
            custom_answer=message_text
        )

        # 3. Move to next level or Synthesize
        if session.current_step < session.total_steps:
            session.current_step += 1
            new_questions = await questionnaire_service.generate_questions(
                session.intent, 
                level=session.current_step,
                previous_answers=session.answers
            )
            session.questions = new_questions
            return self._format_questions(session)
        else:
            # Final Level Reached -> Zenith Synthesis
            prompt_text = await zenith_service.ensemble_synthesis(session.intent, session.answers, "ChatGPT")
            correction = await zenith_service.self_correct_prompt(prompt_text, session.intent)
            final_prompt = correction["refined_prompt"] if correction.get("improvement_made") else prompt_text
            
            # Clear session after completion
            del whatsapp_sessions[phone_number]
            
            return f"🚀 *ZENITH SUPER PROMPT READY*\n\n{final_prompt}\n\n_Session Completed._"

    def _format_questions(self, session: QuestionnaireSession) -> str:
        response = f"🎯 *CAPE Agent - Level {session.current_step}*\n\n"
        response += f"Intent: {session.intent.summary}\n\n"
        for q in session.questions:
            response += f"❓ *{q.question_text}*\n"
            if q.options:
                for i, opt in enumerate(q.options):
                    response += f"{i+1}. {opt.label}\n"
            response += "\n"
        response += "_Reply with your choice or a custom answer._"
        return response

whatsapp_service = WhatsAppService()
