import pytest
from types import SimpleNamespace
from unittest.mock import Mock


def test_format_empty_history(llm_module):
    assert llm_module.format_history([]) == []


def test_format_user_message(llm_module):
    messages = [
        {"role": "user", "content": "Hello"}
    ]

    result = llm_module.format_history(messages)

    assert result == [
        {
            "role": "user",
            "parts": [{"text": "Hello"}]
        }
    ]


def test_format_model_message(llm_module):
    messages = [
        {"role": "model", "content": "Hi there!"}
    ]

    result = llm_module.format_history(messages)

    assert result == [
        {
            "role": "model",
            "parts": [{"text": "Hi there!"}]
        }
    ]


def test_format_multiple_messages(llm_module):
    messages = [
        {"role": "user", "content": "Hello"},
        {"role": "model", "content": "Hi"},
        {"role": "user", "content": "How are you?"}
    ]

    result = llm_module.format_history(messages)

    assert [item["role"] for item in result] == [
        "user", "model", "user"
    ]

    assert [
        item["parts"][0]["text"] for item in result
    ] == [
        "Hello", "Hi", "How are you?"
    ]


def test_format_excludes_database_metadata(llm_module):
    messages = [
        {
            "id": 1,
            "role": "user",
            "content": "Hello",
            "created_at": "2026-12-13 19:00:00"
        }
    ]

    result = llm_module.format_history(messages)

    assert result == [
        {
            "role": "user",
            "parts": [{"text": "Hello"}]
        }
    ]


def test_format_unicode_message(llm_module):
    message = "Hello 世界 😊"

    result = llm_module.format_history([
        {"role": "user", "content": message}
    ])

    assert result[0]["parts"][0]["text"] == message


def test_stream_multiple_chunks(llm_module, monkeypatch):
    mock_generate = Mock(return_value=[
        SimpleNamespace(text="Hello"),
        SimpleNamespace(text=" "),
        SimpleNamespace(text="World")
    ])

    monkeypatch.setattr(
        llm_module.client.models,
        "generate_content_stream",
        mock_generate
    )

    result = list(llm_module.stream_response([]))

    assert result == ["Hello", " ", "World"]


def test_stream_skips_empty_chunks(llm_module, monkeypatch):
    mock_generate = Mock(return_value=[
        SimpleNamespace(text="Hello"),
        SimpleNamespace(text=None),
        SimpleNamespace(text=""),
        SimpleNamespace(text="World")
    ])

    monkeypatch.setattr(
        llm_module.client.models,
        "generate_content_stream",
        mock_generate
    )

    result = list(llm_module.stream_response([]))

    assert result == ["Hello", "World"]


def test_stream_empty_response(llm_module, monkeypatch):
    mock_generate = Mock(return_value=[])

    monkeypatch.setattr(
        llm_module.client.models,
        "generate_content_stream",
        mock_generate
    )

    assert list(llm_module.stream_response([])) == []


def test_stream_request_arguments(llm_module, monkeypatch):
    mock_generate = Mock(return_value=[
        SimpleNamespace(text="Hi")
    ])

    monkeypatch.setattr(
        llm_module.client.models,
        "generate_content_stream",
        mock_generate
    )

    messages = [
        {"role": "user", "content": "Hello"}
    ]

    list(llm_module.stream_response(messages))

    mock_generate.assert_called_once_with(
        model="gemini-3.5-flash-lite",
        contents=[
            {
                "role": "user",
                "parts": [{"text": "Hello"}]
            }
        ]
    )


def test_stream_api_failure(llm_module, monkeypatch):
    mock_generate = Mock(
        side_effect=RuntimeError("Simulated API failure")
    )

    monkeypatch.setattr(
        llm_module.client.models,
        "generate_content_stream",
        mock_generate
    )

    with pytest.raises(RuntimeError, match="Simulated API failure"):
        list(llm_module.stream_response([]))


def test_interrupted_stream(llm_module, monkeypatch):
    def failing_stream():
        yield SimpleNamespace(text="Partial response")

        raise RuntimeError("Simulated stream interruption")

    mock_generate = Mock(return_value=failing_stream())

    monkeypatch.setattr(
        llm_module.client.models,
        "generate_content_stream",
        mock_generate
    )

    generator = llm_module.stream_response([])

    assert next(generator) == "Partial response"

    with pytest.raises(
        RuntimeError,
        match="Simulated stream interruption"
    ):
        next(generator)