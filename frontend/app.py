import streamlit as st
import requests
from collections.abc import Iterator

BACKEND_URL = "http://127.0.0.1:8000"


def load_history() -> list[dict]:
    response = requests.get(
        f"{BACKEND_URL}/history",
        timeout=10
    )

    response.raise_for_status()

    messages = response.json()

    history = []

    for message in messages:
        role = message["role"]

        if role == "model":
            role = "assistant"

        history.append({
            "role": role,
            "content": message["content"]
        })

    return history


def stream_message(message: str) -> Iterator[str]:
    with requests.post(
        f"{BACKEND_URL}/chat",
        json={"message": message},
        timeout=60,
        stream=True
    ) as response:

        response.raise_for_status()

        for chunk in response.iter_content(
            chunk_size=None,
            decode_unicode=True
        ):
            if chunk:
                yield chunk


st.title("LLM Chat Assistant")

if "messages" not in st.session_state:
    st.session_state.messages = load_history()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

prompt = st.chat_input("Ask me anything...")

if prompt:
    with st.chat_message("user"):
        st.write(prompt)

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("assistant"):
        response = st.write_stream(
            stream_message(prompt)
        )

    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })