import sqlite3
import pytest
from unittest.mock import Mock
from backend import database


def test_root_endpoint(api_client):
    response = api_client.get("/")

    assert response.status_code == 200


def test_health_endpoint(api_client):
    response = api_client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_about_endpoint(api_client):
    response = api_client.get("/about")

    assert response.status_code == 200
    assert response.json()["developer"] == "Aaron"


def test_unknown_endpoint(api_client):
    response = api_client.get("/unknown")

    assert response.status_code == 404


def test_empty_history(api_client):
    response = api_client.get("/history")

    assert response.status_code == 200
    assert response.json() == []


# Section B

def test_valid_chat(api_client):
    response = api_client.post(
        "/chat",
        json={"message": "Hello"}
    )

    assert response.status_code == 200
    assert response.text == "Hello from the AI!"


def test_chat_content_type(api_client):
    response = api_client.post(
        "/chat",
        json={"message": "Hello"}
    )

    assert response.headers["content-type"].startswith(
        "text/plain"
    )


def test_chat_persistence(api_client):
    response = api_client.post(
        "/chat",
        json={"message": "Hello"}
    )

    assert response.status_code == 200

    history = api_client.get("/history").json()

    assert len(history) == 2

    assert history[0]["role"] == "user"
    assert history[0]["content"] == "Hello"

    assert history[1]["role"] == "model"
    assert history[1]["content"] == "Hello from the AI!"


def test_conversation_context(api_client, monkeypatch):
    from backend import main

    mock_stream = Mock(
        side_effect=lambda messages: iter(["AI response"])
    )

    monkeypatch.setattr(
        main,
        "stream_response",
        mock_stream
    )

    api_client.post(
        "/chat",
        json={"message": "My name is Aaron"}
    )

    response = api_client.post(
        "/chat",
        json={"message": "What is my name?"}
    )

    assert response.status_code == 200

    assert mock_stream.call_count == 2

    messages = mock_stream.call_args.args[0]

    assert [
        message["content"] for message in messages
    ] == [
        "My name is Aaron",
        "AI response",
        "What is my name?"
    ]

    assert [
        message["role"] for message in messages
    ] == [
        "user",
        "model",
        "user"
    ]


def test_chat_whitespace_normalization(api_client):
    response = api_client.post(
        "/chat",
        json={"message": "  Hello  "}
    )

    assert response.status_code == 200

    history = api_client.get("/history").json()

    assert history[0]["content"] == "Hello"

# Section C - Validation and deletion testing

@pytest.mark.parametrize("payload", [
    {"message": ""},
    {"message": "   "},
    {"message": 123},
    {"message": None},
    {"message": "a" * 10001},
    {},
])
def test_invalid_chat_request(api_client, payload):
    response = api_client.post(
        "/chat",
        json=payload
    )

    assert response.status_code == 422

    history = api_client.get("/history").json()

    assert history == []


def test_delete_history(api_client):
    api_client.post(
        "/chat",
        json={"message": "Hello"}
    )

    response = api_client.delete("/history")

    assert response.status_code == 200

    history = api_client.get("/history").json()

    assert history == []


def test_delete_empty_history(api_client):
    response = api_client.delete("/history")

    assert response.status_code == 200

    assert api_client.get("/history").json() == []


# Section D
def test_database_read_failure(api_client, monkeypatch):
    from backend import main

    monkeypatch.setattr(
        main,
        "get_messages",
        Mock(
            side_effect=sqlite3.OperationalError(
                "Simulated database failure"
            )
        )
    )

    response = api_client.get("/history")

    assert response.status_code == 500
    assert "detail" in response.json()


def test_database_write_failure(api_client, monkeypatch):
    from backend import main

    monkeypatch.setattr(
        main,
        "save_message",
        Mock(
            side_effect=sqlite3.OperationalError(
                "Simulated write failure"
            )
        )
    )

    response = api_client.post(
        "/chat",
        json={"message": "Hello"}
    )

    assert response.status_code == 500
    assert "detail" in response.json()

    assert database.get_messages() == []


def test_database_delete_failure(api_client, monkeypatch):
    from backend import main

    database.save_message("user", "Existing message")

    monkeypatch.setattr(
        main,
        "clear_messages",
        Mock(
            side_effect=sqlite3.OperationalError(
                "Simulated deletion failure"
            )
        )
    )

    response = api_client.delete("/history")

    assert response.status_code == 500
    assert "detail" in response.json()

    assert len(database.get_messages()) == 1


def test_interrupted_chat_stream(api_client, monkeypatch):
    from backend import main

    def failing_stream(messages):
        yield "Partial response"

        raise RuntimeError("Simulated stream failure")

    monkeypatch.setattr(
        main,
        "stream_response",
        failing_stream
    )

    with pytest.raises(
        RuntimeError,
        match="Simulated stream failure"
    ):
        api_client.post(
            "/chat",
            json={"message": "Hello"}
        )

    history = database.get_messages()

    assert len(history) == 1
    assert history[0]["role"] == "user"


def test_empty_chat_response(api_client, monkeypatch):
    from backend import main

    monkeypatch.setattr(
        main,
        "stream_response",
        lambda messages: iter([])
    )

    response = api_client.post(
        "/chat",
        json={"message": "Hello"}
    )

    assert response.status_code == 200
    assert response.text == ""

    history = database.get_messages()

    assert len(history) == 1
    assert history[0]["role"] == "user"