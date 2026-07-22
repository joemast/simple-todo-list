# Implementation Scope: Simple TODO-List Application

## Included
- Build a Python application with a browser-facing TODO-list UI and an API.
- Implement task creation, viewing, editing, completion/reopening, and deletion.
- Keep the local browser user session through a cookie, with durable TODO data while that cookie exists.
- Start a new empty TODO list when the browser cookie is removed or expires.
- Do not implement an authorization flow.
- Add pytest-based API and Chromium Playwright UI automated tests.
- Add Docker Compose configuration for the application service and database service.
- Execute Chromium Playwright UI end-to-end tests from a separate Docker Compose test container against the containerized application and database.
- Add a README with setup, run, and test instructions.

## Excluded
- Authentication, registration, and authorization.
- Requirements not stated in the request, including production deployment, validation/error behavior, and user-facing documentation beyond the README.

## Open Decisions for Focus Stage
- Select the Python web framework and application structure.
- Define the TODO data model, validation, and error behavior.
- Select a durable persistence implementation for Docker Compose and define its relationship to session cookies.