from fastapi import FastAPI
from backend.schemas import ChatRequest
from backend.llm import stream_response
from fastapi.responses import StreamingResponse

# create an application instance
app = FastAPI()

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


@app.post("/chat")
def chat(data: ChatRequest):
    return StreamingResponse(
        stream_response(data.message),
        media_type="text/plain"  # tells the client what kinf of content it is receivingA
    )