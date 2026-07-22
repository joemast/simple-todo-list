# Testing Plan Draft: Simple TODO-List Application

## Test Objectives
- Verify that a browser user can manage only their own TODO list without authorization.
- Verify all required create, view, edit, complete/reopen, and delete operations through the JSON API and browser UI.
- Verify task persistence across a new browser context carrying the same session cookie.
- Verify cookie removal produces a new empty TODO list.
- Verify the README commands are accurate enough to set up, run, and test the project.
- Verify Docker Compose starts the application and PostgreSQL service, the application can use the containerized database, and the Chromium Playwright UI end-to-end suite can run from a separate Compose test container.

## Key Risks
- Session ownership failure could expose or mutate another local session's tasks.
- Cookie/session lifecycle may fail to preserve tasks across a browser restart or may incorrectly restore data after cookie removal.
- UI JavaScript may fail to reflect API success or error responses.
- Invalid input may create empty or malformed tasks.
- The application may start before PostgreSQL is ready or may fail to use the Compose database configuration.

## Prioritized Checks

### High Priority
- Create a valid task and retrieve it through the API in the same session.
- Update task title; set completed, then reopen it; and delete the task through the API.
- Reject blank or invalid task titles with a client error and no stored task.
- Prove a second cookie session cannot list, update, or delete a first session's task.
- Prove the same cookie session retains tasks after a new browser context is opened.
- Prove clearing the cookie yields an empty list and cannot access the prior session's task.
- In Chromium, complete the visible create, edit, complete/reopen, and delete workflow.
- Start Docker Compose from a clean state and verify the application becomes reachable only after its PostgreSQL dependency is healthy.
- Create and retrieve a task through the Compose-hosted application to prove the containerized database connection works.
- Run the Chromium Playwright UI end-to-end suite from a separate Compose test container against the Compose-hosted Flask application and PostgreSQL database.

### Medium Priority
- API returns 404 when a task ID is absent or belongs to another session.
- API response shapes and status codes match the documented contract.
- Chromium UI displays the empty-list state and task completion state.
- The browser UI displays or retains useful input feedback for invalid creation.
- README setup, server-start, API-test, and UI-test commands are executable on a clean local environment.
- README Docker Compose start, stop, and reset-data commands are executable.

### Low Priority
- Verify presentation details such as responsive layout or visual styling beyond controls remaining usable.
- Exercise repeated rapid UI actions only after core API and UI flows are stable.

## Test Design Notes
- Use state-transition coverage for `active -> completed -> active` and terminal deletion.
- Use equivalence partitions for task titles: valid non-blank string, empty string, whitespace-only string, missing value, and a value exceeding the chosen maximum length.
- Use a two-session decision table: owner versus non-owner cookie session crossed with read, update, and delete actions. The owner succeeds; non-owner receives no task data and cannot mutate it.
- Model cookie handling as two states: existing session cookie retains tasks; absent cookie creates an empty session.

## Environment and Data Notes
- API tests use a temporary SQLite database and Flask test clients with independent cookie jars; Compose verification uses PostgreSQL.
- API tests remain pytest and Flask test-client integration tests with temporary SQLite storage.
- Chromium tests use pytest-playwright in a separate Compose test container against the Compose-hosted application and isolated browser contexts.
- Browser test data is created through the UI unless a test explicitly verifies an API-to-UI persistence boundary.
- The API test environment sets a known Flask secret and test configuration with no external service; Docker and Docker Compose are required only for the Playwright UI end-to-end suite.

## Open Questions
- The exact maximum task-title length is a technical decision; tests will parameterize the chosen boundary.
- The persistent-cookie lifetime needs a technical default; the required behavior is verified by retaining then clearing the cookie, not by waiting for real-time expiry.
- No performance target, cross-browser requirement, analytics, or deployment environment beyond Docker Compose is specified.