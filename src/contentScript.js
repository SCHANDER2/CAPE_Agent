console.log("CAPE Content Script Loaded");

// Function to inject the CAPE button
function injectCAPEButton() {
  const selectors = [
    '#prompt-textarea', // ChatGPT
    'div[contenteditable="true"]', // Claude & Gemini
    'textarea'
  ];

  for (const selector of selectors) {
    const inputField = document.querySelector(selector);
    if (inputField && !inputField.parentElement.querySelector('.cape-enhance-btn')) {
      const btn = document.createElement('button');
      btn.innerHTML = '✨ CAPE';
      btn.className = 'cape-enhance-btn';
      btn.style.cssText = `
        position: absolute;
        right: 10px;
        top: -40px;
        background: #6366f1;
        color: white;
        border: none;
        padding: 5px 10px;
        border-radius: 5px;
        cursor: pointer;
        z-index: 9999;
        font-family: sans-serif;
        font-weight: bold;
      `;

      btn.addEventListener('click', (e) => {
        e.preventDefault();
        const rawInput = inputField.innerText || inputField.value;
        chrome.runtime.sendMessage({ type: "OPEN_CAPE_FUNNEL", rawInput });
      });

      inputField.parentElement.style.position = 'relative';
      inputField.parentElement.appendChild(btn);
    }
  }
}

// Watch for DOM changes to reinject if needed
const observer = new MutationObserver(injectCAPEButton);
observer.observe(document.body, { childList: true, subtree: true });

// Listener for final prompt injection
chrome.runtime.onMessage.addListener((request) => {
  if (request.type === "INJECT_PROMPT") {
    const selectors = ['#prompt-textarea', 'div[contenteditable="true"]', 'textarea'];
    for (const selector of selectors) {
      const inputField = document.querySelector(selector);
      if (inputField) {
        if (inputField.tagName === 'DIV') {
          inputField.innerText = request.prompt;
        } else {
          inputField.value = request.prompt;
        }
        // Trigger input event to enable send button on sites
        inputField.dispatchEvent(new Event('input', { bubbles: true }));
        break;
      }
    }
  }
});
