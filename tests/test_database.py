from backend import database


def test_empty_database(test_db):
    messages = database.get_messages()

    assert messages == []


def test_save_user_message(test_db):
    database.save_message("user", "Hello")

    messages = database.get_messages()

    assert len(messages) == 1
    assert messages[0]["role"] == "user"
    assert messages[0]["content"] == "Hello"


def test_save_model_message(test_db):
    database.save_message("model", "Hi there!")

    messages = database.get_messages()

    assert len(messages) == 1
    assert messages[0]["role"] == "model"
    assert messages[0]["content"] == "Hi there!"


def test_message_order(test_db):
    database.save_message("user", "Hello")
    database.save_message("model", "Hi there!")
    database.save_message("user", "How are you?")

    messages = database.get_messages()

    assert len(messages) == 3
    assert messages[0]["content"] == "Hello"
    assert messages[1]["content"] == "Hi there!"
    assert messages[2]["content"] == "How are you?"


def test_clear_messages(test_db):
    database.save_message("user", "Hello")
    database.save_message("model", "Hi there!")

    database.clear_messages()

    assert database.get_messages() == []