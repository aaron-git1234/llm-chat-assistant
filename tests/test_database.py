import sqlite3
import pytest
from backend import database


def test_database_initialization(test_db):
    assert test_db.exists()


def test_empty_database(test_db):
    assert database.get_messages() == []


def test_save_user_message(test_db):
    database.save_message("user", "Hello")

    messages = database.get_messages()

    assert len(messages) == 1
    assert messages[0]["role"] == "user"
    assert messages[0]["content"] == "Hello"


def test_save_model_message(test_db):
    database.save_message("model", "Hello there!")

    messages = database.get_messages()

    assert len(messages) == 1
    assert messages[0]["role"] == "model"
    assert messages[0]["content"] == "Hello there!"


def test_message_order(test_db):
    database.save_message("user", "First message")
    database.save_message("model", "Second message")
    database.save_message("user", "Third message")

    messages = database.get_messages()

    assert len(messages) == 3

    assert [message["content"] for message in messages] == [
        "First message",
        "Second message",
        "Third message"
    ]


def test_clear_messages(test_db):
    database.save_message("user", "Hello")
    database.save_message("model", "Hi")

    database.clear_messages()

    assert database.get_messages() == []


def test_clear_empty_database(test_db):
    database.clear_messages()

    assert database.get_messages() == []


def test_database_initialization_is_idempotent(test_db):
    database.save_message("user", "Existing message")

    database.init_db()

    messages = database.get_messages()

    assert len(messages) == 1
    assert messages[0]["content"] == "Existing message"


def test_invalid_role(test_db):
    with pytest.raises(sqlite3.IntegrityError):
        database.save_message("invalid_role", "Hello")

    assert database.get_messages() == []


def test_null_content(test_db):
    with pytest.raises(sqlite3.IntegrityError):
        database.save_message("user", None)

    assert database.get_messages() == []


def test_sql_injection_input(test_db):
    message = "Hello'); DROP TABLE messages; --"

    database.save_message("user", message)

    messages = database.get_messages()

    assert len(messages) == 1
    assert messages[0]["content"] == message

    database.save_message("model", "Table still exists")

    assert len(database.get_messages()) == 2


def test_message_persistence(test_db):
    database.save_message("user", "Persistent message")

    connection = sqlite3.connect(test_db)

    try:
        row = connection.execute(
            "SELECT content FROM messages"
        ).fetchone()

        assert row[0] == "Persistent message"

    finally:
        connection.close()


def test_message_metadata(test_db):
    database.save_message("user", "Hello")

    message = database.get_messages()[0]

    assert isinstance(message["id"], int)
    assert message["id"] > 0
    assert message["created_at"] is not None


def test_unicode_message(test_db):
    message = "Hello 世界 😊"

    database.save_message("user", message)

    assert database.get_messages()[0]["content"] == message