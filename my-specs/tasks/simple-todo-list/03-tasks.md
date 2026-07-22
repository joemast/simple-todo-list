# Tasks: Simple TODO-List Application

## Stage 0: Version-Control Setup
- [ ] Initialize this workspace as a Git repository and create the `main` base branch.
- [ ] Create working branch `feat/simple-todo-list` from `main`.

## Stage 1: Application Foundation and Data Layer
- [ ] Add dependency configuration, Flask app factory, local entry point, and test configuration.
- [ ] Add database configuration and `todos` schema with session ownership and task state fields, using PostgreSQL in Docker Compose and SQLite in isolated tests.
- [ ] Add signed persistent cookie session initialization using an opaque random session ID.
- [ ] Implement title validation (1-200 non-whitespace characters) and configure a 30-day persistent cookie lifetime.
- [ ] Configure pytest and pytest-playwright Chromium support.
- [ ] Add repository/unit tests for schema, validation, and session-owned data primitives.
- [ ] Add README prerequisite and initial setup instructions.
- [ ] Verify database configuration supports PostgreSQL and temporary SQLite test databases, creates a session cookie, initializes schema, and Stage 1 pytest checks pass.
- [ ] Commit Stage 1 as a standalone commit: `feat: add Flask session and database foundation`.

## Stage 2: Session-Scoped TODO API
- [ ] Implement session-scoped repository/service operations for create, list, title update, completion update, and deletion.
- [ ] Add JSON API routes for list, create, update, and delete with documented response shapes and status codes.
- [ ] Return JSON `400` errors for invalid titles and `404` errors for unknown/non-owner tasks; never accept client-supplied session IDs.
- [ ] Add pytest API CRUD and active-completed-active transition tests.
- [ ] Add pytest API validation, response-contract, unknown-task, and two-session-isolation tests.
- [ ] Add pytest API persistence-with-same-cookie and empty-list-after-cookie-clear tests.
- [ ] Update README API behavior and local route documentation.
- [ ] Verify all Stage 2 API MUST and SHOULD automation checks pass using temporary SQLite storage.
- [ ] Commit Stage 2 as a standalone commit: `feat: add session-scoped TODO API`.

## Stage 3: Browser UI Layer
- [ ] Add root TODO page template and static browser assets.
- [ ] Add accessible UI controls for create, edit, complete/reopen, and delete actions.
- [ ] Add empty-list, completed-task, and invalid-input feedback states.
- [ ] Connect browser interactions to the JSON API without adding authorization UI or unsupported task features.
- [ ] Add Chromium Playwright test for the full visible CRUD and completion/reopen workflow.
- [ ] Add Chromium Playwright tests for empty/completed display, invalid creation feedback, and a clean browser context after cookie removal.
- [ ] Update README browser usage and Chromium prerequisites.
- [ ] Verify all Stage 3 Chromium MUST automation checks pass.
- [ ] Commit Stage 3 as a standalone commit: `feat: add TODO browser interface`.

## Stage 4: Docker Compose Runtime
- [ ] Add an application Dockerfile and `docker-compose.yml` with Flask application and PostgreSQL services.
- [ ] Configure environment-driven Flask secret, database URL, and PostgreSQL credentials without committing runtime secrets.
- [ ] Add a persistent PostgreSQL volume, database health check, and application startup after database readiness.
- [ ] Initialize the application schema safely during container startup.
- [ ] Add a separate `test-ui` Compose service using a Python Playwright Chromium image, gated on healthy application/database services and configured with the internal application URL.
- [ ] Add a Docker Compose smoke check that starts the stack and verifies a task API create/list round trip against PostgreSQL.
- [ ] Configure `docker compose --profile test run --rm test-ui` to run the complete Chromium Playwright UI end-to-end suite against the Compose-hosted Flask and PostgreSQL services.
- [ ] Add README Docker/Compose prerequisites plus start, UI-test, logs, stop, and database-reset commands.
- [ ] Verify `docker compose up --build` and `docker compose --profile test run --rm test-ui` pass from a clean container environment.
- [ ] Commit Stage 4 as a standalone commit: `feat: add Docker Compose runtime`.

## Stage 5: Delivery Verification and Documentation
- [ ] Complete README Docker/Compose prerequisites, installation, database behavior, Compose start/stop/reset, UI-test, and cookie-reset instructions.
- [ ] Run the full pytest unit/API suite using its existing temporary-SQLite configuration.
- [ ] Run the complete Chromium Playwright UI end-to-end suite with the `test-ui` Compose service against the Compose-hosted server.
- [ ] Run the Docker Compose container smoke check.
- [ ] Validate README Compose setup, run, stop, reset, and test commands from a clean container environment.
- [ ] Record intentionally deferred checks: cross-browser, additional viewport, rapid-action, and real-time cookie-expiry behavior.
- [ ] Verify evidence for acceptance criteria AC1-AC12 and repair only defects found by planned validation.
- [ ] Commit Stage 5 as a standalone commit: `docs: verify TODO app delivery`.