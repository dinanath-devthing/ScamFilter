from collections import defaultdict
from threading import Lock


class SessionStore:
    """Small in-memory session store. Data is lost when the server restarts."""

    def __init__(self, max_messages: int = 20):
        self.max_messages = max_messages
        self._sessions = defaultdict(list)
        self._lock = Lock()

    def get_history(self, session_id: str) -> list[dict]:
        with self._lock:
            return list(self._sessions.get(session_id, []))

    def add_turn(self, session_id: str, message: str, result: dict) -> None:
        turn = {
            "message": message,
            "category": result["category"],
            "reason": result["reason"],
            "confidence": result["confidence"],
        }

        with self._lock:
            history = self._sessions[session_id]
            history.append(turn)
            if len(history) > self.max_messages:
                del history[: len(history) - self.max_messages]

    def clear(self, session_id: str) -> None:
        with self._lock:
            self._sessions.pop(session_id, None)
