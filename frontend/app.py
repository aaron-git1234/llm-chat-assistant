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

def handle_request_error(error: requests.exceptions.RequestException) -> None:
    if isinstance(error, requests.exceptions.Timeout):
        st.error("The request timed out. Please try again later.")

    elif isinstance(error, requests.exceptions.ConnectionError):
        st.error("Unable to connect to the server. Please try again later")

    elif isinstance(error, requests.exceptions.HTTPError):
        response = error.response

        if response is not None:
            if response.status_code == 422:
                st.error("Invalid message. Please check your input.")

            elif response.status_code == 429:
                st.error("Usage limit reached. Please try again later.")

            elif response.status_code == 503:
                st.error("The service is temporarily unavailable.")

            elif response.status_code >= 500:
                st.error("A server error occurred. Please try again later.")

            else:
                st.error("The request could not be completed.")

        else:
            st.error("An HTTP error occurred.")

    else:
        st.error("An unexpected communication error occurred.")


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
        try: 
            clear_history()

        except requests.exceptions.RequestException as e:
            handle_request_error(e)
        else:
            st.session_state.messages = []
            st.rerun()

    st.divider()

    st.caption("Developed by Aaron")


if "messages" not in st.session_state:
    try:
        st.session_state.messages = load_history()

    except requests.exceptions.RequestException as e:
        handle_request_error(e)
        st.stop()


for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])


prompt = st.chat_input("Ask me anything...")

if prompt is not None:
    prompt = prompt.strip()

    if not prompt:
        st.warning("Please enter a non-empty message.")

    elif len(prompt) > 10000:
        st.warning("Your message must not exceed 10,000 characters.")

    else:
        with st.chat_message("user"):
            st.write(prompt)

        try:
            with st.chat_message("assistant"):
                with st.spinner("Generating response..."):
                    response = st.write_stream(
                        stream_message(prompt)
                    )

        except requests.exceptions.RequestException as e:
            handle_request_error(e)

        else:
            if response:
                st.session_state.messages.append({
                    "role": "user",
                    "content": prompt
                })

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response
                })

            else:
                st.error("The AI returned an empty response.")