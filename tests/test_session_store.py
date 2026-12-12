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


def test_evaluation_calculates_precision_and_keeps_feedback():
    store = SessionStore()
    turn = store.add_turn("session-a", "Send money", {
        "category": "scam",
        "reason": "Requests payment",
        "confidence": 96,
    })

    evaluated = store.evaluate_turn(
        "session-a",
        turn["id"],
        "safe",
        "It was a reminder between friends",
    )

    metrics = store.get_evaluation("session-a")

    assert evaluated["match"] is False
    assert evaluated["feedback_reason"] == "It was a reminder between friends"
    assert metrics["evaluated"] == 1
    assert metrics["mismatches"] == 1
    assert metrics["precision"] == 0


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
