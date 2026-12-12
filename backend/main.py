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

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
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
    save_message("user", data.message)

    messages = get_messages()

    return StreamingResponse(
        stream_and_save(messages),
        media_type="text/plain"  # tells the client what kind of content it is receivingA
    )

# register an HTTP GET endpoint
@app.get("/history")
def get_history():
    return get_messages()

@app.delete("/history")
def delete_history():
    clear_messages()

    return {
        "message": "Conversation history cleared"
    }