# Simple TODO List

## Prerequisites

Docker and Docker Compose are the only required development and test tools.

## Run tests

Run the Stage 1 test suite in the application container:

```sh
docker compose run --rm --no-deps app pytest
```