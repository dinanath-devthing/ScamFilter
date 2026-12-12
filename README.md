# Scam Message Filter AI

A beginner-friendly chatbot that asks for a message and uses Google's Gemini model to classify it as:

- `safe`
- `spam`
- `scam`
- `phishing`

## Setup

1. Create a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

3. Create a `.env` file:

```text
GOOGLE_API_KEY=your_google_api_key_here
```

You can copy `.env.example` as a starting point.

4. Run the chatbot:

```powershell
python main.py
```

Enter `quit` or `exit` to stop.

## Test

```powershell
python -m pytest
```

This project is a learning tool, not a replacement for official scam or security services.
