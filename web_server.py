from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from pydantic import BaseModel, Field
from pathlib import Path
from threading import Lock
from getpass import getpass

from provider import GeminiProvider
from openai_provider import OpenAIProvider
from discussion import DiscussionEngine

import json
import uvicorn


app = FastAPI()

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["127.0.0.1"]
)

history = []
attempts = 0
lock = Lock()
engine = None


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


@app.get("/")
def home():
    return FileResponse(
        Path(__file__).with_name("relay_web.html")
    )


@app.get("/api/state")
def get_state():
    return {
        "remaining": 3 - attempts,
        "history": history
    }


@app.post("/api/discuss")
def discuss(data: Question, request: Request):
    global attempts

    if request.headers.get("origin") != "http://127.0.0.1:8765":
        raise HTTPException(403, "Invalid origin.")

    if not data.question.strip():
        raise HTTPException(400, "Question is empty.")

    if not lock.acquire(blocking=False):
        raise HTTPException(409, "Discussion already running.")

    try:
        if attempts >= 3:
            raise HTTPException(400, "Session limit reached.")

        attempts += 1

        context = json.dumps(history, ensure_ascii=False)

        prompt = f"""
Previous discussion:
{context}

Current question:
{data.question}

Treat previous responses as reference material.
Answer in the user's language.
Keep your answer concise.
"""

        result = engine.discuss(prompt)

        history.append({
            "question": data.question,
            "gpt": result["answer_a"]["text"],
            "gemini": result["answer_b"]["text"],
            "gpt_review": result["review_a"]["text"],
            "gemini_review": result["review_b"]["text"]
        })

        return get_state()

    except HTTPException:
        raise

    except Exception as error:
        print("Discussion failed:", type(error).__name__)
        raise HTTPException(
            502,
            "Provider request failed."
        )

    finally:
        lock.release()


if __name__ == "__main__":
    api_key = getpass("Gemini API key: ")

    engine = DiscussionEngine(
        OpenAIProvider(),
        GeminiProvider(api_key)
    )

    uvicorn.run(app, host="127.0.0.1", port=8765)