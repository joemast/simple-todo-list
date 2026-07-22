# Test Automation Plan: Simple TODO-List Application

## Automation Goals
Automate all acceptance-critical behavior using a pyramid-shaped suite: fast repository/API checks cover data, validation, and session isolation; a small Chromium Playwright layer covers the visible task-management workflow and cookie reset.

## MUST Automate
- API create, list, edit, complete/reopen, and delete behavior for the current cookie session.
- API rejection of blank or invalid titles.
- API session isolation for list, update, and delete operations.
- API persistence with the same cookie session across a new test client/browser context.
- API empty-list behavior after clearing the session cookie.
- Chromium UI create, edit, complete/reopen, and delete workflow.
- Chromium UI empty state after cookie removal.
- Docker Compose startup and a database-backed API smoke check.
- Chromium Playwright UI end-to-end suite from a separate Compose test container against the Compose-hosted application and PostgreSQL database.

## SHOULD Automate
- API 404 response for unknown or other-session task IDs.
- JSON response contract and status-code assertions for each API operation.
- Chromium UI empty-list, completed-state, and invalid-input feedback states.
- A README smoke check that validates documented commands or a CI equivalent once the project runner is available.
- Docker Compose health/readiness and persistent-volume smoke checks when container tooling is available.

## COULD Automate
- UI layout checks at additional viewport sizes.
- Rapid repeated-action behavior.
- Real-time cookie-expiry testing; this is less stable than clearing the cookie in a controlled test.

## Recommended Test Levels
| Level | Framework | Coverage |
| --- | --- | --- |
| Repository/unit | pytest | Task state transitions, title validation, session ownership query constraints |
| API/integration | pytest + Flask test client | Route contracts, persistence, cookie-backed session lifecycle, isolation |
| UI/end-to-end | Docker Compose `test-ui` + pytest-playwright Chromium | Visible CRUD workflow, completion display, empty state, and cookie reset against Compose-hosted Flask and PostgreSQL |
| Container smoke | Docker Compose + pytest or shell check | Application and PostgreSQL readiness, database-backed API task round trip |

## Test Code Sketches

```python
# pytest API integration
def test_owner_can_manage_a_task(client):
    # Arrange: obtain the client-created local cookie session.
    # Act: POST task, PATCH title, PATCH completed true/false, DELETE task.
    # Assert: each response has contract status/data; final GET has no task.

def test_other_cookie_session_cannot_access_task(owner_client, other_client):
    # Arrange: owner_client creates a task.
    # Act: other_client lists, patches, and deletes its ID.
    # Assert: list is empty; mutation requests return 404; owner task remains.

def test_clearing_cookie_starts_an_empty_list(client):
    # Arrange: client creates a task.
    # Act: clear its Flask session cookie, then GET /api/todos.
    # Assert: a new cookie session is created and its list is empty.
```

```python
# pytest-playwright Chromium end-to-end
def test_user_manages_todos_in_browser(page):
    # Arrange: open the TODO page.
    # Act: create task; edit it; complete; reopen; delete through visible controls.
    # Assert: each expected list state is rendered.

def test_browser_cookie_clear_shows_empty_list(browser, live_server):
    # Arrange: context one creates a task and captures its storage state.
    # Act: create a fresh context without the session cookie and open the page.
    # Assert: the task is absent and the empty state is visible.

def test_compose_runtime_persists_a_created_task(compose_stack):
    # Arrange: start application and PostgreSQL services and wait for health checks.
    # Act: create then list a task through the exposed API.
    # Assert: the task round trips through the Compose-hosted database.

def test_compose_ui_suite_uses_postgres(playwright_page, compose_base_url):
    # Arrange: Docker Compose starts PostgreSQL, the app, and the Playwright test-ui service.
    # Act: execute visible CRUD and cookie-reset workflows against compose_base_url.
    # Assert: Chromium sees state produced by the Compose-hosted application.
```

## Manual-Only or Deferred Checks
- No manual authorization testing is needed because authorization is deliberately out of scope.
- Cross-browser coverage is deferred because Chromium is the agreed target.
- Deployment, monitoring, load, and accessibility audits are deferred because they are not specified; basic semantic controls remain part of implementation quality.

## Open Questions
- The final maximum title length and cookie lifetime will be supplied by implementation configuration and reflected in boundary tests.
- The exact test-server fixture and pytest-playwright plugin setup are implementation details to resolve while scaffolding the project.
- Docker and Docker Compose availability are required for the container smoke check and Compose-hosted Playwright UI suite.