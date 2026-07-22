# Simple TODO List

## Prerequisites

Docker and Docker Compose are the only required development and test tools.

## Run tests

Run the Stage 1 test suite in the application container:

```sh
docker compose run --rm --no-deps app pytest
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