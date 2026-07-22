from pathlib import Path

import pytest

from todo_app import create_app


@pytest.fixture
def app(tmp_path: Path):
    return create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test-secret-key",
            "DATABASE_URL": f"sqlite:///{tmp_path / 'todos.sqlite3'}",
        }
    )


@pytest.fixture
def client(app):
    return app.test_client()