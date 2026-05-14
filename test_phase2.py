import requests
import json
import time

BASE_URL = "http://localhost:8005"

def test_phase_2():
    print("--- Phase 2: Persona & Context Intake ---")
    raw_input = {"text": "Create a secure API for user authentication in FastAPI."}
    params = {
        "username": "dev_user_01",
        "persona": "Senior Security Auditor",
        "scan_dir": "." # Scan current CAPE_Agent dir
    }
    response = requests.post(f"{BASE_URL}/analyze", json=raw_input, params=params)
    session = response.json()
    session_id = session["session_id"]
    
    print(f"Session ID: {session_id}")
    print(f"Applied Persona: {session['selected_persona']}")
    print(f"Context Captured (Length): {len(session['local_context']) if session['local_context'] else 0}")

    # Level 1 MCQ Sim
    questions = session["questions"]
    answers = []
    for q in questions:
        selected = [q['options'][0]['value']] if q['options'] else ["N/A"]
        answers.append({"question_id": q["id"], "selected_values": selected})
    
    requests.post(f"{BASE_URL}/session/{session_id}/answers", json=answers)

    print("\n--- Synthesis with Context & Persona ---")
    response = requests.post(f"{BASE_URL}/session/{session_id}/synthesize", params={"target_engine": "Claude"})
    final = response.json()
    
    print(f"Applied Persona in Final: {final['applied_persona']}")
    print("\nGenerated Prompt (Preview):")
    print(final['prompt_text'][:800] + "...")

if __name__ == "__main__":
    time.sleep(5) # Wait for server
    test_phase_2()
