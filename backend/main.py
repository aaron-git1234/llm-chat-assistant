from fastapi import FastAPI
from backend.schemas import ChatRequest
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
    return {"reply": data.message}