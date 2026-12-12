import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from src.classifier import ScamClassifier


load_dotenv()

app = FastAPI(title="Scam Message Filter AI")
BASE_DIR = Path(__file__).resolve().parent.parent
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

classifier = ScamClassifier(api_key=os.getenv("GOOGLE_API_KEY", "")) if os.getenv("GOOGLE_API_KEY") else None


class MessageRequest(BaseModel):
    message: str = Field(min_length=1, max_length=5000)


@app.get("/", response_class=HTMLResponse)
def home():
    return (BASE_DIR / "static" / "index.html").read_text(encoding="utf-8")


@app.post("/api/check")
def check_message(request: MessageRequest):
    if classifier is None:
        raise HTTPException(status_code=500, detail="GOOGLE_API_KEY is missing. Add it to the .env file.")

    try:
        return classifier.classify(request.message)
    except (RuntimeError, ValueError) as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
