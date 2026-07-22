from collections.abc import Mapping
from typing import Any

from flask import Blueprint, jsonify, request

from .database import create_todo, delete_todo, list_todos, update_todo
from .session import ensure_session_id
from .validation import validate_title

api = Blueprint("api", __name__, url_prefix="/api")


def serialize_todo(todo: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "id": todo["id"],
        "title": todo["title"],
        "completed": bool(todo["completed"]),
    }


def error_response(message: str, status_code: int):
    return jsonify({"error": message}), status_code


@api.get("/todos")
def get_todos():
    todos = list_todos(ensure_session_id())
    return jsonify({"todos": [serialize_todo(todo) for todo in todos]})


@api.post("/todos")
def post_todo():
    payload = request.get_json(silent=True)
    title = payload.get("title") if isinstance(payload, dict) else None
    try:
        title = validate_title(title)
    except ValueError as error:
        return error_response(str(error), 400)

    todo = create_todo(ensure_session_id(), title)
    return jsonify({"todo": serialize_todo(todo)}), 201


@api.patch("/todos/<int:todo_id>")
def patch_todo(todo_id: int):
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return error_response("Request body must be a JSON object", 400)

    title = payload.get("title") if "title" in payload else None
    completed = payload.get("completed") if "completed" in payload else None
    if title is not None:
        try:
            title = validate_title(title)
        except ValueError as error:
            return error_response(str(error), 400)
    if completed is not None and not isinstance(completed, bool):
        return error_response("Completed must be a boolean", 400)
    if title is None and completed is None:
        return error_response("Provide title or completed", 400)

    todo = update_todo(todo_id, ensure_session_id(), title, completed)
    if todo is None:
        return error_response("Todo not found", 404)
    return jsonify({"todo": serialize_todo(todo)})


@api.delete("/todos/<int:todo_id>")
def remove_todo(todo_id: int):
    if not delete_todo(todo_id, ensure_session_id()):
        return error_response("Todo not found", 404)
    return "", 204