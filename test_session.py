import requests
import json
import time

BASE_URL = "http://localhost:8003"

def test_full_funnel():
    print("--- Phase 1: Intake ---")
    raw_input = {"text": "I want a prompt for a python script that cleans a messy CSV file and handles missing values."}
    response = requests.post(f"{BASE_URL}/analyze", json=raw_input)
    session = response.json()
    session_id = session["session_id"]
    print(f"Session ID: {session_id}")
    print(f"Domain: {session['intent']['domain']}")
    print(f"Level 1 Questions: {len(session['questions'])}")

    for level in range(1, 4):
        print(f"\n--- Level {level} Questionnaire ---")
        questions = session["questions"]
        answers = []
        for q in questions:
            print(f"Q: {q['question_text']}")
            # Simulate picking the first option
            selected = [q['options'][0]['value']] if q['options'] else ["N/A"]
            print(f"A: {selected}")
            answers.append({
                "question_id": q["id"],
                "selected_values": selected,
                "custom_answer": None
            })
        
        # Submit answers and get next level or finish
        response = requests.post(f"{BASE_URL}/session/{session_id}/answers", json=answers)
        session = response.json()
        if not session["questions"] and level < 3:
            print("No more questions returned early?")
            break

    print("\n--- Final Synthesis ---")
    response = requests.post(f"{BASE_URL}/session/{session_id}/synthesize", params={"target_engine": "Claude"})
    final = response.json()
    print(f"Confidence Score: {final['confidence_score']}/100")
    print("\nGenerated Prompt Snippet:")
    print(final['prompt_text'][:500] + "...")

if __name__ == "__main__":
    time.sleep(5) # Wait for server
    try:
        test_full_funnel()
    except Exception as e:
        print(f"Error: {e}")
