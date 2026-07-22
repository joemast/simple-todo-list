import sqlite3
from typing import Any

from flask import current_app, g


def get_db() -> Any:
    if "db" not in g:
        database_url = current_app.config["DATABASE_URL"]
        if database_url.startswith("sqlite:///"):
            database_path = database_url.removeprefix("sqlite:///")
            connection = sqlite3.connect(database_path)
            connection.row_factory = sqlite3.Row
        elif database_url.startswith(("postgres://", "postgresql://")):
            import psycopg

            connection = psycopg.connect(database_url)
        else:
            raise ValueError("DATABASE_URL must use sqlite or PostgreSQL")

        g.db = connection
    return g.db


def close_db(_error: BaseException | None = None) -> None:
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def init_db() -> None:
    connection = get_db()
    primary_key_definition = (
        "INTEGER PRIMARY KEY"
        if isinstance(connection, sqlite3.Connection)
        else "BIGSERIAL PRIMARY KEY"
    )
    cursor = connection.cursor()
    try:
        cursor.execute(
            f"""
            CREATE TABLE IF NOT EXISTS todos (
                id {primary_key_definition},
                session_id TEXT NOT NULL,
                title TEXT NOT NULL,
                completed BOOLEAN NOT NULL DEFAULT FALSE,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS todos_session_id_idx ON todos (session_id)"
        )
    finally:
        cursor.close()
    connection.commit()


def get_owned_todo(todo_id: int, session_id: str) -> Any:
    connection = get_db()
    cursor = connection.cursor()
    placeholder = "?" if isinstance(connection, sqlite3.Connection) else "%s"
    try:
        cursor.execute(
            f"SELECT * FROM todos WHERE id = {placeholder} AND session_id = {placeholder}",
            (todo_id, session_id),
        )
        return cursor.fetchone()
    finally:
        cursor.close()