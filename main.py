import os

from dotenv import load_dotenv

from src.classifier import ScamClassifier


def print_result(result: dict) -> None:
    print("\nResult")
    print("------")
    print(f"Category: {result['category'].upper()}")
    print(f"Reason: {result['reason']}")
    print(f"Confidence: {result['confidence']}%")


def main() -> None:
    load_dotenv()

    try:
        classifier = ScamClassifier(api_key=os.getenv("GOOGLE_API_KEY", ""))
    except ValueError as error:
        print(error)
        return

    print("Scam Message Filter AI")
    print("Enter 'quit' to exit.\n")

    while True:
        message = input("Message: ").strip()

        if message.lower() in {"quit", "exit"}:
            print("Goodbye!")
            break

        if not message:
            print("Please enter a message.\n")
            continue

        try:
            print("Checking message...")
            print_result(classifier.classify(message))
        except (RuntimeError, ValueError) as error:
            print(f"Error: {error}")

        print()


if __name__ == "__main__":
    main()
