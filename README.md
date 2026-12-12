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

4. Run the terminal chatbot:

```powershell
python main.py
```

Enter `quit` or `exit` to stop.

## Run the web UI

```powershell
python -m uvicorn src.app:app --reload
```

Open `http://127.0.0.1:8000`. Earlier messages are kept in an in-memory server session for the browser, included as context for the next classification, and cleared when the server restarts or the session is cleared. Messages are not stored in a database.

## Test

```powershell
python -m pytest
```

This project is a learning tool, not a replacement for official scam or security services.
