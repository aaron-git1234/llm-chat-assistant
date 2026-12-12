import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "chat.db"


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)

    return connection



def init_db() -> None:
    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL CHECK (role IN ('user', 'model')),
                content TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()

    finally:
        connection.close()


def save_message(role: str, content: str) -> None:
    connection = get_connection()

    sql_statement = """
        INSERT INTO messages (role, content)
        VALUES (?, ?)
    """

    parameters = (role, content)

    try:
        connection.execute(sql_statement, parameters)
        connection.commit()

    finally:
        connection.close()


def get_messages() -> list[dict]:
    connection = get_connection() # oopen a connection to our existing SQLite database

    connection.row_factory = sqlite3.Row # by default, sqlite returns each retrieved rows as a tuple
    try:
        cursor = connection.execute(
            """
            SELECT id, role, content, created_at
            FROM messages
            ORDER BY id ASC
            """
        )

        rows = cursor.fetchall() # stores them in a Python list

        return [dict(row) for row in rows] # converting rows into dictionaries
    
    finally:
        connection.close()

def clear_messages() -> None:
    connection = get_connection()

    try:
        connection.execute("DELETE FROM messages")
        connection.commit()

    finally:
        connection.close()

