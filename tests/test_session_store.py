from src.session_store import SessionStore


def test_sessions_are_isolated():
    store = SessionStore()
    result = {
        "category": "safe",
        "reason": "Normal message",
        "confidence": 95,
    }

    store.add_turn("session-a", "Hello", result)

    assert len(store.get_history("session-a")) == 1
    assert store.get_history("session-b") == []


def test_clear_removes_session_history():
    store = SessionStore()
    result = {
        "category": "spam",
        "reason": "Promotional text",
        "confidence": 88,
    }

    store.add_turn("session-a", "Buy now", result)
    store.clear("session-a")

    assert store.get_history("session-a") == []
