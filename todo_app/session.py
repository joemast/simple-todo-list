import secrets

from flask import session

SESSION_ID_KEY = "todo_session_id"


def ensure_session_id() -> str:
    session_id = session.get(SESSION_ID_KEY)
    if session_id is None:
        session_id = secrets.token_urlsafe(32)
        session[SESSION_ID_KEY] = session_id
        session.permanent = True
    return session_id