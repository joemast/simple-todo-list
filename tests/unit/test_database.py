from todo_app.database import get_db, get_owned_todo


def test_schema_initialization_creates_todos_table(app):
    with app.app_context():
        row = get_db().execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'todos'"
        ).fetchone()

    assert row["name"] == "todos"


def test_owned_todo_lookup_does_not_return_another_session_task(app):
    with app.app_context():
        connection = get_db()
        cursor = connection.execute(
            "INSERT INTO todos (session_id, title) VALUES (?, ?)",
            ("owner-session", "Private task"),
        )
        connection.commit()

        todo = get_owned_todo(cursor.lastrowid, "owner-session")
        other_session_todo = get_owned_todo(cursor.lastrowid, "other-session")

    assert todo["title"] == "Private task"
    assert other_session_todo is None