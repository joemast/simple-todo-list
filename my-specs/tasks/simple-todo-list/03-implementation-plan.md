# Implementation Plan: Simple TODO-List Application

## Goal
Deliver a standalone Flask TODO-list application with a browser UI, JSON API, signed persistent cookie session, PostgreSQL in Docker Compose, SQLite for isolated tests, pytest API tests, pytest-playwright Chromium UI tests, and a README.

## Version Control Strategy
The workspace is not currently a Git repository. Before implementation, initialize Git with a `main` base branch, then create `feat/simple-todo-list` from `main`. Use this single working branch because the five stages are small, sequential layers with no independent release or rollback requirement. Each stage receives its own standalone conventional commit so it remains reviewable and revertible. Separate per-stage branches are not warranted.

## Delivery Stages

### Stage 1: Application Foundation and Data Layer
- Scope: Establish the Flask application package, dependency configuration, database configuration, schema, connection lifecycle, and session-ID creation.
- Implementation tasks:
  - Add a Flask app factory with test configuration support and a deterministic test secret.
  - Define project dependencies for Flask, pytest, pytest-playwright, and browser-test support.
  - Add an application entry point and database initialization supporting PostgreSQL in Docker Compose and SQLite in isolated tests.
  - Create a `todos` table with task ID, opaque owning session ID, title, completion state, and timestamps.
  - Generate a cryptographically random opaque session ID for a browser without one; store it in Flask's signed persistent session cookie.
  - Set technical defaults: task titles allow 1-200 non-whitespace characters; persistent cookie lifetime is 30 days.
- Test tasks:
  - Add repository/unit tests for title validation, schema initialization, and session-owned data access primitives.
- Automation tasks:
  - Configure pytest to run unit/API tests and configure pytest-playwright for Chromium.
- Non-coding tasks:
  - Document required Python and Playwright installation prerequisites in the README skeleton.
- Dependencies: Git baseline and working branch from Stage 0.
- Completion criteria: The app configuration supports PostgreSQL and temporary SQLite test databases, creates a signed persistent session cookie on first request, initializes schema, and the Stage 1 pytest suite passes.

### Stage 2: Session-Scoped TODO API
- Scope: Implement JSON API CRUD behavior over the database layer.
- Implementation tasks:
  - Add create, list, update-title, set-completion, and delete repository/service operations filtered by the current opaque session ID.
  - Add `GET /api/todos`, `POST /api/todos`, `PATCH /api/todos/<id>`, and `DELETE /api/todos/<id>`.
  - Return `400` JSON errors for missing, blank, or overly long titles; return `404` when a task is unknown or belongs to another session.
  - Return `201` for creation, `200` with task JSON for reads/updates, and `204` for deletion.
  - Never accept a user or session ID from client input; no authentication or authorization routes are added.
- Test tasks:
  - Add API tests for task CRUD, active-to-completed-to-active state transition, validation boundaries, response shape/status, 404 behavior, and two-session isolation.
  - Add tests that preserve a cookie session in a new client and verify durable task retrieval.
  - Add tests that clear the cookie and verify a new, empty task list with no access to prior tasks.
- Automation tasks:
  - Mark all API CRUD, validation, isolation, persistence, and cookie-reset checks as MUST automation in pytest.
  - Add SHOULD-level API contract tests for JSON shapes and unknown task IDs.
- Non-coding tasks: Update the README API section with route usage and expected local behavior.
- Dependencies: Stage 1 application, schema, and session lifecycle.
- Completion criteria: All required API routes meet their contract; owner/non-owner and cookie lifecycle tests pass against temporary SQLite storage.

### Stage 3: Browser UI Layer
- Scope: Implement the server-rendered TODO page and browser interactions backed by the API.
- Implementation tasks:
  - Add the root page template and static JavaScript/CSS assets.
  - Add accessible controls for task creation, editing, completing/reopening, and deletion.
  - Render empty-list and completed-task states.
  - Call the JSON API from the UI and keep the visible list synchronized after successful actions or input errors.
  - Exclude sign-in, registration, authorization, filtering, due dates, tags, priorities, and task ordering features.
- Test tasks:
  - Add Chromium Playwright tests for the full visible task lifecycle and the empty/completed states.
  - Add a Chromium test that starts a clean browser context without the session cookie and verifies the empty list.
  - Add a SHOULD-level UI assertion for invalid creation feedback.
- Automation tasks:
  - Keep end-to-end coverage focused on the required workflow and cookie reset; defer cross-browser, multi-viewport, rapid-action, and real-time-expiry checks.
- Non-coding tasks: Update README browser usage notes and Chromium test prerequisites.
- Dependencies: Stage 2 stable JSON API contract.
- Completion criteria: Chromium Playwright tests pass for create, edit, complete, reopen, delete, empty state, and cookie-cleared reset; no authorization UI is present.

### Stage 4: Docker Compose Runtime
- Scope: Provide a container-only local launch path for the Flask service and PostgreSQL database.
- Implementation tasks:
  - Add an application Dockerfile and `docker-compose.yml` defining application and PostgreSQL services.
  - Configure Compose environment values for the Flask secret, database URL, and PostgreSQL credentials without committing runtime secrets.
  - Add a persistent PostgreSQL volume, database health check, and application startup that waits for the healthy database.
  - Run application schema initialization safely during application service startup.
  - Add a separate `test-ui` Compose service based on a Python Playwright Chromium image; gate it on healthy application/database dependencies and pass the internal application URL as test configuration.
- Test tasks:
  - Start the Compose stack from a clean state and verify the application is reachable only after PostgreSQL is healthy.
  - Create and list a task through the Compose-hosted API to prove PostgreSQL connectivity and schema initialization.
  - Run the complete Chromium Playwright UI end-to-end suite through the `test-ui` Compose service against the Compose-hosted Flask and PostgreSQL services.
- Automation tasks:
  - Add a container smoke check and a `test-ui` Compose command; record Docker/Docker Compose as environment prerequisites for container verification and UI tests.
- Non-coding tasks:
  - Add README instructions for `docker compose up`, the Compose UI-test command, service URL, logs, stopping services, and resetting the PostgreSQL volume.
- Dependencies: Stages 1-3.
- Completion criteria: `docker compose up --build` starts healthy application and PostgreSQL services; a task API round trip succeeds against PostgreSQL; `docker compose --profile test run --rm test-ui` passes the Chromium UI suite; documented Compose start, stop, reset, and UI-test commands work.

### Stage 5: Delivery Verification and Documentation
- Scope: Finalize project documentation and execute the complete automated validation set.
- Implementation tasks:
  - Make only defects discovered by the planned verification suite; do not add scope.
- Test tasks:
  - Run all repository/unit and API tests in their existing temporary-SQLite test configuration.
  - Run all Chromium pytest-playwright UI tests through the `test-ui` Compose service against the Compose-hosted application server.
  - Execute the README Docker Compose start, run, stop, reset, and test commands from a clean container environment.
- Automation tasks:
  - Verify documented commands run the existing API suite, Compose-hosted Chromium UI suite, and Compose container smoke check.
  - Record deferred automation: cross-browser, additional viewport, rapid-action, and real-time cookie-expiry checks.
- Non-coding tasks:
  - Complete the README with Docker/Compose prerequisites, installation, database initialization behavior, Compose start/stop/reset commands, API-test command, UI-test command, and the cookie-reset behavior.
- Dependencies: Stages 1-4.
- Completion criteria: All automated suites and container smoke checks pass; README Compose commands work from a clean container setup; acceptance criteria AC1-AC12 have recorded test or documentation evidence.

## Cross-Stage Risks and Notes
- The cookie is an intentional local-session boundary, not authentication. Clearing it must create a new empty list, even though old SQLite rows remain until a future cleanup policy is designed.
- Flask's signed session cookie must contain only the opaque session ID, not task data.
- PostgreSQL is required for containerized local operation because local database facilities are unavailable; SQLite is only an isolated-test adapter. Multi-node deployment is not planned.
- API and UI tests must stay aligned with the same CRUD and error contract.
- No performance, deployment beyond Docker Compose, analytics, rollout, support, or cross-browser requirements are in scope.