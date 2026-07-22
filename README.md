# Simple TODO List

## Prerequisites

Docker and Docker Compose are the only required development and test tools.

## Run locally

Build and start the application:

```sh
docker compose up --build app
```

Open [http://localhost:8000](http://localhost:8000) in a browser. Stop the
foreground process with `Ctrl+C`. The application waits for PostgreSQL to be
healthy and initializes its schema during startup.

## Run tests

Run the Stage 1 test suite in the application container:

```sh
docker compose run --rm --no-deps app pytest
```

Run the unit and API suites in the application container:

```sh
docker compose run --rm --no-deps app pytest tests/unit tests/api
```

Run Chromium end-to-end tests against the Compose-hosted Flask and PostgreSQL
services:

```sh
docker compose --profile test run --rm test-ui
```

Run the PostgreSQL-backed API smoke check:

```sh
docker compose exec -T app python scripts/compose_smoke.py
```

Show service logs, stop the stack, or remove PostgreSQL data:

```sh
docker compose logs -f
docker compose down
docker compose down -v
```

## API

The API stores TODOs against the signed browser session cookie. Clearing that
cookie starts a new empty TODO list; it does not delete the former session's
stored records.

| Method | Route | Behavior |
| --- | --- | --- |
| `GET` | `/api/todos` | List the current session's TODOs. |
| `POST` | `/api/todos` | Create a TODO with JSON `{"title": "..."}`. |
| `PATCH` | `/api/todos/<id>` | Update JSON `title` and/or boolean `completed`. |
| `DELETE` | `/api/todos/<id>` | Delete a TODO. |

Successful creation returns `201`; reads and updates return `200`; deletion
returns `204`. Invalid JSON values return `400`, and unknown or other-session
TODO IDs return `404`.

## Browser interface

Open the application root to manage the current browser session's tasks. The
page supports adding tasks, inline title edits, completion/reopen toggles, and
deletion. Invalid input is shown as inline feedback without discarding the
current page state.

Chromium end-to-end coverage runs from the dedicated `test-ui` Docker Compose
service against the Compose-hosted application and PostgreSQL database.