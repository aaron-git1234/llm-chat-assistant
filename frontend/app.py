import streamlit as st
import requests
from collections.abc import Iterator

st.set_page_config(
    page_title="LLM Chat Assistant",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="expanded"
)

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


def clear_history() -> None:
    response = requests.delete(
        f"{BACKEND_URL}/history",
        timeout=10
    )

    response.raise_for_status()


st.title("🤖 LLM Chat Assistant")

st.caption(
    "AI-powered conversations with persistent memory."
)

with st.sidebar:
    st.header("About")

    st.write(
        "An AI-powered conversational assistant "
        "with streaming responses and persistent memory."
    )

    st.divider()

    st.subheader("Model")
    st.write("Gemini 3.5 Flash-Lite")

    st.subheader("Technology Stack")
    st.markdown("""
    - Python
    - FastAPI
    - Streamlit
    - SQLite
    - Google Gemini API
    """)

    st.divider()

    confirm_clear = st.checkbox(
        "Confirm deletion of all messages"
    )

    if st.button(
        "Clear conversation",
        disabled=not confirm_clear
    ):
        clear_history()

        st.session_state.messages = []

        st.rerun()

    st.divider()

    st.caption("Developed by Aaron")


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
        with st.spinner("Generating response..."):
            response = st.write_stream(
                stream_message(prompt)
            )

    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })