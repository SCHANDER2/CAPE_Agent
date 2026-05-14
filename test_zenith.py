import requests
import json
import time

BASE_URL = "http://localhost:8008"

def test_project_zenith():
    print("--- Project Zenith: The Final Test ---")
    
    # Test Fact-Checking (Hallucination)
    raw_input = {
        "text": "I want a React component that uses the built-in native blockchain database in React 19."
    }
    response = requests.post(f"{BASE_URL}/analyze", json=raw_input)
    session = response.json()
    session_id = session["session_id"]
    print(f"Session ID: {session_id}")

    # Level 1 MCQ Sim
    questions = session["questions"]
    print(f"Level 1 Questions count: {len(questions)}")
    
    answers = []
    for q in questions:
        selected = [q['options'][0]['value']] if q['options'] else ["N/A"]
        # Inject the hallucination into a custom answer if possible
        answers.append({
            "question_id": q["id"], 
            "selected_values": selected,
            "custom_answer": "Must use the native React 19 blockchain storage."
        })
    
    # Submit Level 1 and verify Non-Linear Level 2
    print("\nSubmitting Level 1 answers (Verifying Non-Linear Branching)...")
    response = requests.post(f"{BASE_URL}/session/{session_id}/answers", json=answers)
    session_level2 = response.json()
    print(f"Level 2 Questions count: {len(session_level2['questions'])}")
    print(f"First Level 2 Q: {session_level2['questions'][0]['question_text'][:100]}...")

    # Final Synthesis (Verifying Ensemble, Self-Correction, and Deep Fact-Checking)
    print("\n--- Final Zenith Synthesis (Ensemble + Self-Correction + Fact-Check) ---")
    response = requests.post(f"{BASE_URL}/session/{session_id}/synthesize", params={"target_engine": "Claude", "use_zenith": "true"})
    final = response.json()
    
    print(f"\nFact-Check/Conflicts Detected: {final['conflicts_detected']}")
    print(f"Final Zenith Prompt Quality Score: {final['lint_audit']['score']}/100")
    
    print("\nZenith 'Super Prompt' Snippet:")
    print(final['prompt_text'][:600] + "...")

if __name__ == "__main__":
    time.sleep(5)
    test_project_zenith()
