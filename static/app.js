const form = document.querySelector("#message-form");
const input = document.querySelector("#message-input");
const messages = document.querySelector("#messages");
const submitButton = document.querySelector("#submit-button");
const clearButton = document.querySelector("#clear-button");
const characterCount = document.querySelector("#character-count");

// This array and the DOM only live in the browser. No messages are persisted.
const history = [];

function escapeText(text) {
  const element = document.createElement("div");
  element.textContent = text;
  return element.innerHTML;
}

function renderTurn(item) {
  const turn = document.createElement("article");
  turn.className = "turn";

  if (item.error) {
    turn.innerHTML = `
      <div class="user-message">${escapeText(item.message)}</div>
      <div class="result-message error-message">${escapeText(item.error)}</div>
    `;
  } else {
    turn.innerHTML = `
      <div class="user-message">${escapeText(item.message)}</div>
      <div class="result-message">
        <div class="result-head">
          <span class="badge ${escapeText(item.category)}">${escapeText(item.category)}</span>
          <span class="confidence">${item.confidence}% confidence</span>
        </div>
        <div>${escapeText(item.reason)}</div>
      </div>
    `;
  }

  messages.appendChild(turn);
  messages.scrollTop = messages.scrollHeight;
}

input.addEventListener("input", () => {
  characterCount.textContent = `${input.value.length} / 5000`;
});

clearButton.addEventListener("click", () => {
  history.length = 0;
  messages.innerHTML = `
    <article class="intro">
      <h2>Check a suspicious message</h2>
      <p>Paste the text below to classify it as safe, spam, scam, or phishing.</p>
    </article>
  `;
  input.value = "";
  characterCount.textContent = "0 / 5000";
  input.focus();
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = input.value.trim();

  if (!message) {
    input.focus();
    return;
  }

  submitButton.disabled = true;
  submitButton.textContent = "Checking...";

  try {
    const response = await fetch("/api/check", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "The message could not be checked.");
    }

    const item = {
      message,
      category: data.category,
      reason: data.reason,
      confidence: data.confidence,
    };
    history.push(item);
    renderTurn(item);
  } catch (error) {
    const item = { message, error: error.message };
    history.push(item);
    renderTurn(item);
  } finally {
    input.value = "";
    characterCount.textContent = "0 / 5000";
    submitButton.disabled = false;
    submitButton.textContent = "Check message";
    input.focus();
  }
});
