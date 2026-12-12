import json
import re
from pathlib import Path

from langchain_core.messages import AIMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI


VALID_RESULTS = {"safe", "spam", "scam", "phishing"}


class ScamClassifier:
    """Uses Gemini to classify a message entered by the user."""

    def __init__(self, api_key: str, model: str = "gemini-3.5-flash-lite"):
        if not api_key:
            raise ValueError("GOOGLE_API_KEY is missing. Add it to the .env file.")

        self.model = ChatGoogleGenerativeAI(
            model=model,
            google_api_key=api_key,
            temperature=0,
        )

        instruction_path = Path(__file__).resolve().parent.parent / "instruction.md"
        self.instructions = instruction_path.read_text(encoding="utf-8")

    def classify(self, message: str, history: list[dict] | None = None) -> dict:
        message = message.strip()
        if not message:
            raise ValueError("Please enter a message to check.")

        messages = [HumanMessage(content=self.instructions)]

        for turn in history or []:
            messages.append(HumanMessage(content=turn["message"]))
            messages.append(AIMessage(content=json.dumps({
                "category": turn["category"],
                "reason": turn["reason"],
                "confidence": turn["confidence"],
            })))

            if turn.get("human_label"):
                feedback = (
                    f"Human evaluator correction: the message belongs to "
                    f"{turn['human_label']}, not {turn['category']}"
                )
                if turn.get("feedback_reason"):
                    feedback += f". Reason: {turn['feedback_reason']}"
                messages.append(HumanMessage(content=feedback))

        messages.append(HumanMessage(content=f"New user message:\n{message}"))

        response = self.model.invoke(messages)
        text = str(response.content)

        json_match = re.search(r"\{.*\}", text, re.DOTALL)
        if not json_match:
            raise RuntimeError("The AI returned an unreadable response.")

        try:
            result = json.loads(json_match.group())
        except json.JSONDecodeError as error:
            raise RuntimeError("The AI returned invalid JSON.") from error

        category = str(result.get("category", "")).lower()
        if category not in VALID_RESULTS:
            raise RuntimeError("The AI returned an unknown category.")

        try:
            confidence = max(0, min(100, int(result.get("confidence", 0))))
        except (TypeError, ValueError):
            confidence = 0

        reason = str(result.get("reason", "No explanation was provided."))
        return {"category": category, "reason": reason, "confidence": confidence}
