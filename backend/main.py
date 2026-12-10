from fastapi import FastAPI
from backend.schemas import ChatRequest
from backend.llm import stream_response
from fastapi.responses import StreamingResponse
from contextlib import asynccontextmanager
from backend.database import init_db, get_messages, save_message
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

def stream_and_save(message:str) -> Iterator[str]:
    chunks = []
    for chunk in stream_response(message):
        chunks.append(chunk)
        yield chunk

    full_response = "".join(chunks)

    if full_response:
        save_message("model", full_response)

@app.post("/chat")
def chat(data: ChatRequest):
    save_message("user", data.message)
    return StreamingResponse(
        stream_and_save(data.message),
        media_type="text/plain"  # tells the client what kind of content it is receivingA
    )

# register an HTTP GET endpoint
@app.get("/history")
def get_history():
    return get_messages()