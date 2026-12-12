from pathlib import Path

from src.classifier import ScamClassifier


class FakeResponse:
    content = '{"category": "phishing", "reason": "It asks for a password.", "confidence": 92}'


class FakeModel:
    def invoke(self, messages):
        return FakeResponse()


def test_classify_parses_ai_response():
    classifier = ScamClassifier.__new__(ScamClassifier)
    classifier.model = FakeModel()
    classifier.instructions = "Classify the message."

    result = classifier.classify("Send your password immediately")

    assert result == {
        "category": "phishing",
        "reason": "It asks for a password.",
        "confidence": 92,
    }


def test_history_is_sent_as_model_context():
    class CapturingModel:
        def __init__(self):
            self.messages = None

        def invoke(self, messages):
            self.messages = messages
            return FakeResponse()

    classifier = ScamClassifier.__new__(ScamClassifier)
    classifier.instructions = "Classify the message."
    classifier.model = CapturingModel()

    classifier.classify("Is this suspicious now?", history=[{
        "message": "Send money",
        "category": "scam",
        "reason": "Requests payment",
        "confidence": 96,
    }])

    assert len(classifier.model.messages) == 4
    assert "Send money" in classifier.model.messages[1].content


def test_human_feedback_is_added_to_model_context():
    class CapturingModel:
        def __init__(self):
            self.messages = None

        def invoke(self, messages):
            self.messages = messages
            return FakeResponse()

    classifier = ScamClassifier.__new__(ScamClassifier)
    classifier.instructions = "Classify the message."
    classifier.model = CapturingModel()

    classifier.classify("Classify this follow-up", history=[{
        "message": "A harmless payment reminder",
        "category": "scam",
        "reason": "It mentions payment",
        "confidence": 80,
        "human_label": "safe",
        "feedback_reason": "Payment was for a family lunch",
    }])

    feedback = classifier.model.messages[3].content
    assert "Human evaluator correction" in feedback
    assert "family lunch" in feedback


def test_empty_message_is_rejected():
    classifier = ScamClassifier.__new__(ScamClassifier)

    try:
        classifier.classify("   ")
    except ValueError as error:
        assert str(error) == "Please enter a message to check."
    else:
        raise AssertionError("Empty messages should raise ValueError")


def test_instruction_file_contains_four_few_shot_examples():
    instruction_path = Path(__file__).resolve().parent.parent / "instruction.md"
    instructions = instruction_path.read_text(encoding="utf-8")

    assert "## Few-shot examples" in instructions
    assert instructions.count("Example ") == 4
