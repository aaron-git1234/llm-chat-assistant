import pytest
from pydantic import ValidationError
from backend.schemas import ChatRequest


def test_valid_message():
    request = ChatRequest(message="Hello")

    assert request.message == "Hello"


def test_whitespace_normalization():
    request = ChatRequest(message="  Hello  ")

    assert request.message == "Hello"


def test_numeric_string():
    request = ChatRequest(message="123")

    assert request.message == "123"


@pytest.mark.parametrize("message", [
    "",
    "   ",
    "\t\n",
    123,
    None,
    [],
    {},
])
def test_invalid_message(message):
    with pytest.raises(ValidationError):
        ChatRequest(message=message)


@pytest.mark.parametrize("length", [
    1,
    2,
    9999,
    10000,
])
def test_valid_message_length(length):
    message = "a" * length

    request = ChatRequest(message=message)

    assert len(request.message) == length


@pytest.mark.parametrize("length", [
    0,
    10001,
])
def test_invalid_message_length(length):
    message = "a" * length

    with pytest.raises(ValidationError):
        ChatRequest(message=message)


def test_missing_message():
    with pytest.raises(ValidationError):
        ChatRequest()


def test_length_validation_after_normalization():
    message = "  " + ("a" * 10000) + "  "

    request = ChatRequest(message=message)

    assert len(request.message) == 10000