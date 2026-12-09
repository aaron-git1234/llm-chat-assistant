import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is not configured")

client = genai.Client(api_key=api_key)

def generate_response(message: str) -> str: # what kind of data goes in what kind of data comes out
    response = client.models.generate_content(
        model = "gemini-3.5-flash-lite",
        contents = message
    )

    return response.text

