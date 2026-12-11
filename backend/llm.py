import os
from dotenv import load_dotenv
from google import genai
from collections.abc import Iterator

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is not configured")

client = genai.Client(api_key=api_key)

def format_history(messages: list[dict]) -> list[dict]:
    contents = []

    for message in messages:
        contents.append(
            {
                "role": message["role"],
                "parts": [
                    {"text": message["content"]}
                ]
            }
        )

    return contents


def stream_response(messages: list[dict]) -> Iterator[str]: # returns an iterator whose values are strings

    contents = format_history(messages)

    response = client.models.generate_content_stream( # request a stream of response chunks from Gemini
        model = "gemini-3.5-flash-lite",
        contents = contents
    )

    for chunk in response:  # iterate through the chunks
        if chunk.text: # not every chunk necessarily contains a generated text
            yield chunk.text


