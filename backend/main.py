from fastapi import FastAPI
from backend.schemas import ChatRequest
from backend.llm import stream_response
from fastapi.responses import StreamingResponse
from contextlib import asynccontextmanager
from backend.database import (
    init_db,
    get_messages,
    save_message,
    clear_messages
)
from collections.abc import Iterator
from fastapi import FastAPI, HTTPException
import sqlite3
import logging

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        init_db()
    except (sqlite3.Error, OSError):
        logger.exception("Failed to initialize database")
        raise

    yield

app = FastAPI(lifespan=lifespan)

@app.get("/")
def root():
    return {"message": "Welcome to the LLM Chat Assistant"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/about")
def about():
    return {
        "name": "LLM Chat Assistant",
        "version": "1.0.0",
        "developer": "Aaron"
    }

def stream_and_save(messages: list[dict]) -> Iterator[str]:
    chunks = []
    for chunk in stream_response(messages):
        chunks.append(chunk)
        yield chunk

    full_response = "".join(chunks)

    if full_response:
        save_message("model", full_response)

@app.post("/chat")
def chat(data: ChatRequest):
    try:
        save_message("user", data.message)
        messages = get_messages()

    except (sqlite3.Error, OSError):
        logger.exception("Failed to save or retrieve chat messages")

        raise HTTPException(
            status_code=500,
            detail="Unable to process your message. Please try again later."
        )

    return StreamingResponse(
        stream_and_save(messages),
        media_type="text/plain"
    )

@app.get("/history")
def get_history():
    try:
    
        return get_messages()

    except (sqlite3.Error, OSError):
        logger.exception("Failed to retrieve conversation history")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve conversation history."
        )

@app.delete("/history")
def delete_history():
    try:
        clear_messages()

    except (sqlite3.Error, OSError):
        logger.exception("Failed to clear conversation history")

        raise HTTPException(
            status_code=500,
            detail="Unable to clear conversation history."
        )

    return {"message": "Conversation history cleared"}