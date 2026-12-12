const form = document.querySelector("#message-form");
const input = document.querySelector("#message-input");
const messages = document.querySelector("#messages");
const submitButton = document.querySelector("#submit-button");
const clearButton = document.querySelector("#clear-button");
const characterCount = document.querySelector("#character-count");

// The browser array mirrors the server session for display only.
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
    const alreadyEvaluated = Boolean(item.human_label);
    turn.innerHTML = `
      <div class="user-message">${escapeText(item.message)}</div>
      <div class="result-message">
        <div class="result-head">
          <span class="badge ${escapeText(item.category)}">${escapeText(item.category)}</span>
          <span class="confidence">${item.confidence}% confidence</span>
        </div>
        <div>${escapeText(item.reason)}</div>
        <div class="evaluator" data-turn-id="${escapeText(item.id || "")}">
          <span class="evaluator-label">Human label</span>
          <div class="evaluator-options">
            ${["safe", "spam", "scam", "phishing"].map((label) => `
              <button type="button" data-label="${label}" ${alreadyEvaluated ? "disabled" : ""}>${label}</button>
            `).join("")}
          </div>
          <div class="feedback-row ${alreadyEvaluated && item.human_label !== item.category ? "visible" : ""}">
            <input type="text" maxlength="1000" placeholder="Why did you choose this label?" value="${escapeText(item.feedback_reason || "")}" ${alreadyEvaluated ? "disabled" : ""}>
            <button type="button" class="feedback-button" ${alreadyEvaluated ? "disabled" : ""}>Save feedback</button>
          </div>
        </div>
      </div>
    `;
  }

  messages.appendChild(turn);

  if (!item.error) {
    const evaluator = turn.querySelector(".evaluator");
    const feedbackRow = evaluator?.querySelector(".feedback-row");
    evaluator?.querySelectorAll("[data-label]").forEach((button) => {
      button.addEventListener("click", () => {
        if (button.disabled) return;
        evaluator.querySelectorAll("[data-label]").forEach((option) => option.disabled = true);
        feedbackRow.classList.toggle("visible", button.dataset.label !== item.category);
        evaluator.dataset.selectedLabel = button.dataset.label;

        if (button.dataset.label === item.category) {
          submitEvaluation(item.id, button.dataset.label, "");
        }
      });
    });

    evaluator?.querySelector(".feedback-button")?.addEventListener("click", () => {
      const reason = evaluator.querySelector("input").value.trim();
      if (!evaluator.dataset.selectedLabel) return;
      submitEvaluation(item.id, evaluator.dataset.selectedLabel, reason);
    });
  }

  messages.scrollTop = messages.scrollHeight;
}

async function submitEvaluation(turnId, humanLabel, reason) {
  const response = await fetch("/api/evaluate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      turn_id: turnId,
      human_label: humanLabel,
      feedback_reason: reason,
    }),
  });

  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.detail || "Could not save evaluation.");
  }

  await loadEvaluation();
}

async function loadEvaluation() {
  const response = await fetch("/api/evaluation");
  if (!response.ok) return;

  const data = await response.json();
  document.querySelector("#precision-value").textContent = `${data.precision}%`;
  document.querySelector("#evaluated-value").textContent = data.evaluated;
  document.querySelector("#matches-value").textContent = data.matches;
  document.querySelector("#mismatches-value").textContent = data.mismatches;

  const tableBody = document.querySelector("#evaluation-rows");
  tableBody.innerHTML = data.rows.map((row) => `
    <tr>
      <td>${escapeText(row.message)}</td>
      <td>${escapeText(row.category)}</td>
      <td>${escapeText(row.human_label)}</td>
      <td>${row.category === row.human_label ? "Match" : "Mismatch"}</td>
      <td>${escapeText(row.feedback_reason || "-")}</td>
    </tr>
  `).join("");
}

input.addEventListener("input", () => {
  characterCount.textContent = `${input.value.length} / 5000`;
});

clearButton.addEventListener("click", async () => {
  try {
    await fetch("/api/session/clear", { method: "POST" });
  } catch (error) {
    console.error("Could not clear the server session", error);
  }

  history.length = 0;
  loadEvaluation();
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

async function loadHistory() {
  try {
    const response = await fetch("/api/history");
    if (!response.ok) return;

    const data = await response.json();
    for (const item of data.history) {
      history.push(item);
      renderTurn(item);
    }

    if (history.length > 0) {
      messages.querySelector(".intro")?.remove();
    }
  } catch (error) {
    console.error("Could not load session history", error);
  }
}

loadHistory();
loadEvaluation();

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
      id: data.id,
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
