# Simple TODO List

## Prerequisites

Docker and Docker Compose are the only required development and test tools.
Python, PostgreSQL, pytest, and Playwright do not need to be installed on the
host machine.

## Configuration

Docker Compose supplies development-safe defaults for the Flask secret and
PostgreSQL credentials. Override them for a local environment by exporting
`TODO_SECRET_KEY`, `POSTGRES_DB`, `POSTGRES_USER`, and `POSTGRES_PASSWORD`
before running a Compose command. Do not commit real secrets.

## Run locally

Build and start the application:

```sh
docker compose up --build app
```

Open [http://localhost:8000](http://localhost:8000) in a browser. Stop the
foreground process with `Ctrl+C`. The application waits for PostgreSQL to be
healthy and initializes its schema during startup.

PostgreSQL data is stored in the named `postgres-data` Docker volume, so tasks
remain available across `docker compose down` and later starts. Remove the
volume only when a local database reset is intended.

## Run tests

Run the full non-browser test suite in the application container:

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

## Continuous integration

GitHub Actions runs validation for pull requests targeting `main` and for
pushes to `main`. It uses the same Docker Compose commands as local
verification: unit/API pytest checks, Chromium browser tests against the
Compose-hosted PostgreSQL stack, and the PostgreSQL API smoke check. Image
publishing and deployment are not part of this workflow.

Show service logs, stop the stack, or remove PostgreSQL data:

```sh
docker compose logs -f
docker compose down
docker compose down -v
```

`docker compose down` stops and removes services but preserves TODO data.
`docker compose down -v` also removes `postgres-data` and permanently resets
the local database.

## Session Reset

TODOs belong to the opaque ID in the signed browser session cookie. Clearing
site data for `http://localhost:8000`, using a fresh browser profile, or
waiting for the 30-day cookie lifetime to expire creates a new empty list. The
previous session's records remain in PostgreSQL and are not accessible without
the prior cookie.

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

## Verification

The delivery checks exercise the acceptance criteria as follows:

| Criteria | Evidence |
| --- | --- |
| AC1-AC5 | Chromium workflow covers the browser interface and task CRUD lifecycle. |
| AC6-AC7 | Pytest API cookie-persistence and fresh-cookie tests; Chromium fresh-context test. |
| AC8 | Application-container API tests. |
| AC9 | Dedicated `test-ui` Chromium service. |
| AC10 | Compose application and PostgreSQL services with health checks. |
| AC11 | This Docker Compose setup, run, reset, and testing guide. |
| AC12 | `docker compose --profile test run --rm test-ui`. |
| AC13 | `docker compose run --rm --no-deps app pytest tests/unit tests/api`. |

The following checks are intentionally deferred: cross-browser testing,
additional viewport coverage, rapid repeated-action testing, and real-time
cookie-expiry testing.