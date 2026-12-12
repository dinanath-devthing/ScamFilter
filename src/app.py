import os
import uuid
from pathlib import Path

from dotenv import load_dotenv
from fastapi import Cookie, FastAPI, HTTPException, Response
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from src.classifier import ScamClassifier
from src.session_store import SessionStore


load_dotenv()

app = FastAPI(title="Scam Message Filter AI")
BASE_DIR = Path(__file__).resolve().parent.parent
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

classifier = ScamClassifier(api_key=os.getenv("GOOGLE_API_KEY", "")) if os.getenv("GOOGLE_API_KEY") else None
session_store = SessionStore(max_messages=20)
SESSION_COOKIE = "scam_filter_session"


class MessageRequest(BaseModel):
    message: str = Field(min_length=1, max_length=5000)


class EvaluationRequest(BaseModel):
    turn_id: str = Field(min_length=1)
    human_label: str = Field(pattern="^(safe|spam|scam|phishing)$")
    feedback_reason: str = Field(default="", max_length=1000)


@app.get("/", response_class=HTMLResponse)
def home():
    return (BASE_DIR / "static" / "index.html").read_text(encoding="utf-8")


def get_session_id(response: Response, session_id: str | None) -> str:
    if session_id:
        return session_id

    session_id = str(uuid.uuid4())
    response.set_cookie(
        key=SESSION_COOKIE,
        value=session_id,
        httponly=True,
        samesite="lax",
        max_age=60 * 60 * 24,
    )
    return session_id


@app.get("/api/history")
def get_history(response: Response, session_id: str | None = Cookie(default=None, alias=SESSION_COOKIE)):
    session_id = get_session_id(response, session_id)
    return {"history": session_store.get_history(session_id)}


@app.post("/api/check")
def check_message(request: MessageRequest, response: Response, session_id: str | None = Cookie(default=None, alias=SESSION_COOKIE)):
    if classifier is None:
        raise HTTPException(status_code=500, detail="GOOGLE_API_KEY is missing. Add it to the .env file.")

    session_id = get_session_id(response, session_id)

    try:
        history = session_store.get_history(session_id)
        result = classifier.classify(request.message, history=history)
        turn = session_store.add_turn(session_id, request.message, result)
        return turn
    except (RuntimeError, ValueError) as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.post("/api/evaluate")
def evaluate_turn(request: EvaluationRequest, response: Response, session_id: str | None = Cookie(default=None, alias=SESSION_COOKIE)):
    session_id = get_session_id(response, session_id)

    try:
        evaluated = session_store.evaluate_turn(
            session_id,
            request.turn_id,
            request.human_label,
            request.feedback_reason,
        )
        return {
            "evaluated": evaluated,
            "metrics": session_store.get_evaluation(session_id),
        }
    except KeyError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.get("/api/evaluation")
def get_evaluation(response: Response, session_id: str | None = Cookie(default=None, alias=SESSION_COOKIE)):
    session_id = get_session_id(response, session_id)
    return session_store.get_evaluation(session_id)


@app.post("/api/session/clear")
def clear_session(response: Response, session_id: str | None = Cookie(default=None, alias=SESSION_COOKIE)):
    session_id = get_session_id(response, session_id)
    session_store.clear(session_id)
    return {"cleared": True}
