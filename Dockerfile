FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml ./
COPY todo_app ./todo_app
COPY run.py ./
COPY scripts ./scripts
COPY tests ./tests

RUN pip install --no-cache-dir ".[dev]"

CMD ["python", "run.py"]