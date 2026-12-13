import pytest
from pydantic import ValidationError
from backend.schemas import ChatRequest


def test_valid_message():
    request = ChatRequest(message="Hello")

    assert request.message == "Hello"


def test_empty_message():
    with pytest.raises(ValidationError):
        ChatRequest(message="")


def test_whitespace_only_message():
    with pytest.raises(ValidationError):
        ChatRequest(message="   ")


def test_strip_whitespace():
    request = ChatRequest(message="  Hello  ")

    assert request.message == "Hello"


def test_maximum_message_length():
    message = "a" * 10000

    request = ChatRequest(message=message)

    assert len(request.message) == 10000


def test_exceed_maximum_message_length():
    message = "a" * 10001

    with pytest.raises(ValidationError):
        ChatRequest(message=message)