import requests
import json
import time

BASE_URL = "http://localhost:8005"

def test_phase_3():
    print("--- Phase 3: World-Class Optimizations ---")
    raw_input = {"text": "I want to orchestrate a massive project: Writing a 500-page technical book on AI security."}
    params = {
        "username": "lead_architect",
        "persona": "Senior Security Auditor"
    }
    response = requests.post(f"{BASE_URL}/analyze", json=raw_input, params=params)
    session = response.json()
    session_id = session["session_id"]
    
    print(f"Session ID: {session_id}")

    # Level 1 Sim
    questions = session["questions"]
    answers = []
    # Force a conflict: Detailed content but 'Short/Tweet' length
    for q in questions:
        if "length" in q['question_text'].lower():
            selected = ["Twitter Thread"] # Conflicting with '500-page book'
        else:
            selected = [q['options'][0]['value']] if q['options'] else ["N/A"]
        answers.append({"question_id": q["id"], "selected_values": selected})
    
    requests.post(f"{BASE_URL}/session/{session_id}/answers", json=answers)

    print("\n--- Final Synthesis (Advanced Features) ---")
    response = requests.post(f"{BASE_URL}/session/{session_id}/synthesize", params={"target_engine": "OpenAI"})
    final = response.json()
    
    print(f"Conflicts Detected: {final['conflicts_detected']}")
    print(f"Lint Score: {final['lint_audit']['score']}/100")
    print(f"Production Ready: {final['lint_audit']['is_production_ready']}")
    
    print("\nAPI Payload Preview (OpenAI):")
    print(json.dumps(final['api_payloads']['openai'], indent=2)[:500] + "...")

    if final['multi_prompt_steps']:
        print("\nMulti-Prompt Orchestration Plan:")
        for step in final['multi_prompt_steps'][:3]:
            print(f"- Step {step['step_number']}: {step['goal']}")

if __name__ == "__main__":
    time.sleep(5)
    test_phase_3()
