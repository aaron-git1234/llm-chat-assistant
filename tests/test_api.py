from backend import database


def test_health_endpoint(api_client):
    response = api_client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_valid_chat_message(api_client):
    response = api_client.post(
        "/chat",
        json={"message": "Hello"}
    )

    assert response.status_code == 200
    assert response.text == "Hello from the AI!"


def test_invalid_chat_message(api_client):
    response = api_client.post(
        "/chat",
        json={"message": ""}
    )

    assert response.status_code == 422


def test_chat_persistence(api_client):
    api_client.post(
        "/chat",
        json={"message": "Hello"}
    )

    messages = database.get_messages()

    assert len(messages) == 2
    assert messages[0]["role"] == "user"
    assert messages[0]["content"] == "Hello"
    assert messages[1]["role"] == "model"
    assert messages[1]["content"] == "Hello from the AI!"


def test_conversation_context(api_client, monkeypatch):
    from backend import main

    received_messages = []

    def fake_stream_response(messages):
        received_messages.extend(messages)
        yield "I remember you!"

    api_client.post(
        "/chat",
        json={"message": "My name is Aaron"}
    )

    monkeypatch.setattr(
        main, "stream_response", fake_stream_response
    )

    response = api_client.post(
        "/chat",
        json={"message": "What is my name?"}
    )

    assert response.status_code == 200
    assert len(received_messages) == 3
    assert received_messages[0]["content"] == "My name is Aaron"
    assert received_messages[1]["content"] == "Hello from the AI!"
    assert received_messages[2]["content"] == "What is my name?"


def test_delete_history(api_client):
    api_client.post(
        "/chat",
        json={"message": "Hello"}
    )

    response = api_client.delete("/history")

    assert response.status_code == 200
    assert database.get_messages() == []