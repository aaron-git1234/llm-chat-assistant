import pytest
from backend import database


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    db_path = tmp_path / "test_chat.db"

    monkeypatch.setattr(database, "DB_PATH", db_path)

    database.init_db()

    return db_path


@pytest.fixture
def llm_module(monkeypatch):
    monkeypatch.setenv(
        "GEMINI_API_KEY",
        "test-api-key"
    )

    from backend import llm

    return llm