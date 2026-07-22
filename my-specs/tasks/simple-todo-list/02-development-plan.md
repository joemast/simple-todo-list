# Development Plan: Simple TODO-List Application

## Goal
Build a Python TODO-list application with a browser UI and JSON API. Use Flask for server-rendered pages and HTTP routes, PostgreSQL for the Docker Compose runtime database, SQLite for isolated tests, a signed persistent Flask session cookie containing an opaque session ID, pytest for API tests, and pytest-playwright for Chromium UI tests.

## Proposed Stages

### Stage 1: Project foundation and session-owned storage
- Objective: Establish an executable Flask application with configuration, SQLite schema, and cookie-backed local sessions.
- Main code changes:
  - Add application factory, configuration, dependency manifest, and local-development entry point.
  - Create a database-URL-driven connection lifecycle and schema for session-owned TODO records; PostgreSQL is used in Docker Compose and SQLite in isolated tests.
  - On a request without a session ID, create and store a new opaque ID in Flask's signed persistent cookie.
  - Configure the persistent-cookie lifetime; its exact duration is a technical default, not a product feature.
- Dependencies: Flask, Python standard-library `sqlite3`, pytest.

### Stage 2: TODO domain and JSON API
- Objective: Implement the task lifecycle through a session-isolated API.
- Main code changes:
  - Add task repository/service operations for create, list, update text, set completion state, and delete.
  - Add request validation and consistent JSON error responses.
  - Add session-scoped API routes that never accept a user or session ID from the client payload.
- Dependencies: Stage 1 database and request-session lifecycle.

### Stage 3: Browser UI
- Objective: Provide a usable browser interface for all required task actions.
- Main code changes:
  - Render the TODO page from Flask templates.
  - Add accessible controls to create, edit, complete/reopen, and delete tasks.
  - Use browser JavaScript to call the JSON API and reflect successful state changes in the list.
  - Do not add sign-in, registration, or authorization controls.
- Dependencies: Stage 2 API contract.

### Stage 4: Containerized runtime
- Objective: Provide Docker Compose configuration that starts the application and PostgreSQL database without local Python or database facilities.
- Main code changes:
  - Add an application Dockerfile and `docker-compose.yml` with application and PostgreSQL services.
  - Configure environment-based database connection settings, persistent PostgreSQL volume, service health check, and application startup after database readiness.
  - Ensure schema initialization runs safely when the application service starts.
  - Add a separate `test-ui` Compose service using a Python Playwright Chromium image; make it wait for healthy application and database services and target the application by its Compose service name.
- Dependencies: Stages 1-3.

### Stage 5: Automated tests and documentation
- Objective: Prove API/UI behavior and document local use.
- Main code changes:
  - Add pytest API tests using temporary SQLite databases and isolated Flask test clients.
  - Keep pytest API tests in-process with temporary SQLite storage.
  - Add pytest-playwright Chromium tests that run from the `test-ui` Compose service against the Compose-hosted application server.
  - Add a README covering prerequisites, setup, run, and test commands.
- Dependencies: Stages 1-3.

## Detailed Work Breakdown
1. Define project package boundaries for Flask app factory, data access, templates/static assets, API tests, and browser tests.
2. Define the SQLite schema with a task primary key, owning session ID, title, completion flag, and timestamps.
3. Create one signed persistent session cookie per new browser session and filter every task query by that cookie's opaque session ID.
4. Implement the API contract below, returning JSON and appropriate client errors for invalid input or absent tasks in the current session.
5. Implement the HTML page and browser interactions for every supported action.
6. Test the API behavior, session isolation, and cookie-removal reset behavior.
7. Test the end-to-end Chromium workflow.
8. Add and verify the Docker Compose runtime, then document container-based operation.

## Code Sketches

```python
# app/__init__.py
def create_app(test_config: dict | None = None) -> Flask: ...

# app/session.py
def get_or_create_session_id() -> str:
    """Return the opaque ID held in Flask's signed, persistent session cookie."""

# app/todos.py
@dataclass(frozen=True)
class Todo:
    id: int
    title: str
    completed: bool

def create_todo(connection: sqlite3.Connection, session_id: str, title: str) -> Todo: ...
def list_todos(connection: sqlite3.Connection, session_id: str) -> list[Todo]: ...
def update_todo(connection: sqlite3.Connection, session_id: str, todo_id: int, title: str) -> Todo: ...
def set_todo_completed(connection: sqlite3.Connection, session_id: str, todo_id: int, completed: bool) -> Todo: ...
def delete_todo(connection: sqlite3.Connection, session_id: str, todo_id: int) -> None: ...
```

```text
GET    /                 -> render TODO UI
GET    /api/todos        -> {"todos": [Todo]}
POST   /api/todos        -> create from {"title": string}; return 201 + Todo
PATCH  /api/todos/{id}   -> update title and/or completed; return Todo
DELETE /api/todos/{id}   -> delete; return 204

Invalid or blank title -> 400 JSON error
Task absent from current session -> 404 JSON error
```

## Testability Notes
- `create_app` accepts a test configuration so tests can use a temporary database and deterministic secret key.
- Repository functions receive a connection and session ID directly, making validation, ownership, and state-transition tests independent of HTTP.
- API tests use two separate Flask clients to prove a task cannot be read or mutated across cookie sessions.
- Browser tests operate through visible controls, while API tests assert the direct HTTP contract.

## Risks
- Cookie loss intentionally detaches the browser from prior data; this is required behavior but may leave orphaned session data until a future cleanup policy exists.
- Client-side UI updates can drift from the API contract; end-to-end tests must cover every required task action.
- PostgreSQL is required in the Compose runtime because local database facilities are unavailable; SQLite remains limited to fast isolated tests.

## Assumptions and Open Questions
- Flask is selected as the pragmatic Python web framework.
- PostgreSQL is selected as the durable Docker Compose persistence implementation; SQLite is an isolated-test implementation.
- Task title is the only required task attribute; no due dates, tags, priorities, filters, or ordering rules are in scope.
- The maximum title length and persistent-cookie lifetime are technical defaults to define during implementation.
- Docker Compose is required for local operation; broader deployment, observability, rollout, and support requirements were not provided.