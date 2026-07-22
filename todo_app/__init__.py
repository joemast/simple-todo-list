import os
from datetime import timedelta

from flask import Flask

from .api import api
from .database import close_db, init_db
from .session import ensure_session_id
from .ui import ui


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("TODO_SECRET_KEY", "change-me-for-local-development"),
        DATABASE_URL=os.environ.get("DATABASE_URL", "sqlite:///todo.db"),
        PERMANENT_SESSION_LIFETIME=timedelta(days=30),
        TITLE_MAX_LENGTH=200,
    )

    if test_config is not None:
        app.config.update(test_config)

    app.teardown_appcontext(close_db)

    with app.app_context():
        init_db()

    @app.before_request
    def create_browser_session() -> None:
        ensure_session_id()

    app.register_blueprint(api)
    app.register_blueprint(ui)

    return app