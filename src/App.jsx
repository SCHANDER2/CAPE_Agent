import { useState, useEffect } from 'react';
import './App.css';

const BASE_URL = "http://localhost:8008"; // Change to your ngrok URL for production

function App() {
  const [step, setStep] = useState('IDLE'); // IDLE, ANALYZING, QUESTIONNAIRE, SYNTHESIZING, DONE
  const [rawInput, setRawInput] = useState('');
  const [session, setSession] = useState(null);
  const [answers, setAnswers] = useState({});
  const [finalPrompt, setFinalPrompt] = useState(null);

  const startFunnel = async () => {
    setStep('ANALYZING');
    try {
      const res = await fetch(`${BASE_URL}/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: rawInput })
      });
      const data = await res.json();
      setSession(data);
      setStep('QUESTIONNAIRE');
    } catch (err) {
      alert("Backend not reachable. Ensure server is running on port 8008.");
      setStep('IDLE');
    }
  };

  const submitAnswers = async () => {
    const formattedAnswers = Object.keys(answers).map(id => ({
      question_id: id,
      selected_values: [answers[id]],
      custom_answer: answers[id]
    }));

    const res = await fetch(`${BASE_URL}/session/${session.session_id}/answers`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(formattedAnswers)
    });
    const data = await res.json();
    
    if (data.questions.length > 0) {
      setSession(data);
      setAnswers({});
    } else {
      synthesize();
    }
  };

  const synthesize = async () => {
    setStep('SYNTHESIZING');
    const res = await fetch(`${BASE_URL}/session/${session.session_id}/synthesize?use_zenith=true`, {
      method: 'POST'
    });
    const data = await res.json();
    setFinalPrompt(data);
    setStep('DONE');
  };

  const injectToPage = () => {
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      chrome.tabs.sendMessage(tabs[0].id, {
        type: "INJECT_PROMPT",
        prompt: finalPrompt.prompt_text
      });
    });
  };

  return (
    <div className="cape-container">
      <header>
        <h1>✨ CAPE Zenith</h1>
        <p>Absolute Peak Prompt Engineering</p>
      </header>

      {step === 'IDLE' && (
        <div className="funnel-step">
          <textarea 
            placeholder="Paste your raw idea here..."
            value={rawInput}
            onChange={(e) => setRawInput(e.target.value)}
          />
          <button onClick={startFunnel}>Analyze & Enhance</button>
        </div>
      )}

      {step === 'ANALYZING' && <div className="loader">Analyzing Intent...</div>}

      {step === 'QUESTIONNAIRE' && session && (
        <div className="funnel-step">
          <h3>Level {session.current_step}: {session.intent.domain}</h3>
          {session.questions.map(q => (
            <div key={q.id} className="question">
              <p>{q.question_text}</p>
              <select onChange={(e) => setAnswers({...answers, [q.id]: e.target.value})}>
                <option value="">Select an option...</option>
                {q.options?.map(opt => (
                  <option key={opt.value} value={opt.value}>{opt.label}</option>
                ))}
              </select>
            </div>
          ))}
          <button onClick={submitAnswers}>Next Step</button>
        </div>
      )}

      {step === 'SYNTHESIZING' && <div className="loader">Zenith Ensemble Processing...</div>}

      {step === 'DONE' && finalPrompt && (
        <div className="funnel-step">
          <div className="success-badge">Score: {finalPrompt.lint_audit.score}/100</div>
          <textarea readOnly value={finalPrompt.prompt_text} />
          <button className="primary" onClick={injectToPage}>Inject into Chat</button>
          <button onClick={() => setStep('IDLE')}>Start Over</button>
        </div>
      )}
    </div>
  );
}

export default App;
