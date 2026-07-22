# Simple TODO List Agent Guide

## Project Map

- `todo_app/__init__.py` contains the Flask `create_app` factory, configuration,
  schema initialization, and blueprint registration.
- `todo_app/api.py` owns the JSON API; keep its documented status codes and
  response shapes stable.
- `todo_app/database.py` owns persistence and session-scoped data access.
- `todo_app/session.py` creates the opaque signed-cookie session identifier.
- `todo_app/ui.py`, `templates/`, and `static/` implement the browser UI.
- `tests/unit`, `tests/api`, and `tests/ui` cover unit, API, and Chromium
  browser behavior respectively.

## Required Behavior

- Never accept a client-supplied session ID. Keep every TODO read, update, and
  deletion scoped to the current session ID at the database boundary.
- Validate titles through `validate_title`; titles are trimmed and must contain
  1-200 non-whitespace characters.
- Keep database changes compatible with both SQLite test databases and the
  PostgreSQL Compose service. Preserve each backend's parameter placeholders
  and generated-ID behavior.
- Use accessible labels and roles for browser controls, and update the relevant
  API or UI tests with behavior changes.

## Run And Verify

Docker Compose is the supported development and test environment. Do not
require host-installed Python, PostgreSQL, pytest, or Playwright.

```sh
# Start the application and PostgreSQL at http://localhost:8000
docker compose up --build app

# Run SQLite-backed unit and API tests in the application image
docker compose run --rm --no-deps app pytest tests/unit tests/api

# Run Chromium end-to-end tests against the Compose-hosted services
docker compose --profile test run --rm test-ui

# Exercise a PostgreSQL-backed API round trip on the running application
docker compose exec -T app python scripts/compose_smoke.py
```

Run the narrowest relevant test first, then the appropriate broader suite.

## Reference

[README.md](README.md) is the operational source of truth for setup,
configuration, runtime behavior, and complete test commands.