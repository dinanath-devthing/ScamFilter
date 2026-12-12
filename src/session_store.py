from collections import defaultdict
from threading import Lock
from uuid import uuid4


class SessionStore:
    """Small in-memory session store. Data is lost when the server restarts."""

    def __init__(self, max_messages: int = 20):
        self.max_messages = max_messages
        self._sessions = defaultdict(list)
        self._lock = Lock()

    def get_history(self, session_id: str) -> list[dict]:
        with self._lock:
            return list(self._sessions.get(session_id, []))

    def add_turn(self, session_id: str, message: str, result: dict) -> dict:
        turn = {
            "id": str(uuid4()),
            "message": message,
            "category": result["category"],
            "reason": result["reason"],
            "confidence": result["confidence"],
            "human_label": None,
            "feedback_reason": None,
        }

        with self._lock:
            history = self._sessions[session_id]
            history.append(turn)
            if len(history) > self.max_messages:
                del history[: len(history) - self.max_messages]

            return dict(turn)

    def evaluate_turn(self, session_id: str, turn_id: str, human_label: str, feedback_reason: str = "") -> dict:
        with self._lock:
            for turn in self._sessions.get(session_id, []):
                if turn["id"] == turn_id:
                    turn["human_label"] = human_label
                    turn["feedback_reason"] = feedback_reason.strip()
                    turn["match"] = turn["category"] == human_label
                    return dict(turn)
        raise KeyError("Evaluation record was not found.")

    def get_evaluation(self, session_id: str) -> dict:
        history = self.get_history(session_id)
        evaluated = [turn for turn in history if turn.get("human_label")]
        matches = sum(turn["category"] == turn["human_label"] for turn in evaluated)

        return {
            "evaluated": len(evaluated),
            "matches": matches,
            "mismatches": len(evaluated) - matches,
            "precision": round((matches / len(evaluated)) * 100, 1) if evaluated else 0,
            "rows": evaluated,
        }

    def clear(self, session_id: str) -> None:
        with self._lock:
            self._sessions.pop(session_id, None)
