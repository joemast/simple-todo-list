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
            from psycopg.rows import dict_row

            connection = psycopg.connect(database_url, row_factory=dict_row)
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


def create_todo(session_id: str, title: str) -> Any:
    connection = get_db()
    cursor = connection.cursor()
    placeholder = "?" if isinstance(connection, sqlite3.Connection) else "%s"
    returning_clause = "" if isinstance(connection, sqlite3.Connection) else " RETURNING *"
    try:
        cursor.execute(
            f"INSERT INTO todos (session_id, title) VALUES ({placeholder}, {placeholder})"
            f"{returning_clause}",
            (session_id, title),
        )
        if isinstance(connection, sqlite3.Connection):
            todo_id = cursor.lastrowid
            connection.commit()
            return get_owned_todo(todo_id, session_id)
        todo = cursor.fetchone()
        connection.commit()
        return todo
    finally:
        cursor.close()


def list_todos(session_id: str) -> list[Any]:
    connection = get_db()
    cursor = connection.cursor()
    placeholder = "?" if isinstance(connection, sqlite3.Connection) else "%s"
    try:
        cursor.execute(
            f"SELECT * FROM todos WHERE session_id = {placeholder} ORDER BY id",
            (session_id,),
        )
        return list(cursor.fetchall())
    finally:
        cursor.close()


def update_todo(todo_id: int, session_id: str, title: str | None, completed: bool | None) -> Any:
    todo = get_owned_todo(todo_id, session_id)
    if todo is None:
        return None

    updates: list[str] = []
    values: list[Any] = []
    if title is not None:
        updates.append("title = {placeholder}")
        values.append(title)
    if completed is not None:
        updates.append("completed = {placeholder}")
        values.append(completed)
    if not updates:
        return todo

    connection = get_db()
    placeholder = "?" if isinstance(connection, sqlite3.Connection) else "%s"
    cursor = connection.cursor()
    try:
        assignments = ", ".join(update.format(placeholder=placeholder) for update in updates)
        cursor.execute(
            f"UPDATE todos SET {assignments}, updated_at = CURRENT_TIMESTAMP "
            f"WHERE id = {placeholder} AND session_id = {placeholder}",
            (*values, todo_id, session_id),
        )
        connection.commit()
    finally:
        cursor.close()
    return get_owned_todo(todo_id, session_id)


def delete_todo(todo_id: int, session_id: str) -> bool:
    connection = get_db()
    cursor = connection.cursor()
    placeholder = "?" if isinstance(connection, sqlite3.Connection) else "%s"
    try:
        cursor.execute(
            f"DELETE FROM todos WHERE id = {placeholder} AND session_id = {placeholder}",
            (todo_id, session_id),
        )
        deleted = cursor.rowcount == 1
        connection.commit()
        return deleted
    finally:
        cursor.close()