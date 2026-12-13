# Support Ticket API

A FastAPI project for creating, listing, filtering, and classifying support tickets. Classification assigns a category and priority and generates a short summary.

## Run locally

Requires Python 3.12+ and `uv`. On a fresh clone, run:

```bash
cp .env.example .env
uv sync --locked
uv run --locked fastapi dev app/main.py
```

Open the [interactive API docs](http://127.0.0.1:8000/docs) to try the endpoints. The default configuration uses a fake classifier. To use Ollama, start it locally and set `LLM_PROVIDER=ollama` and `LLM_MODEL` to an installed model in `.env`.

## PostgreSQL setup

With Docker running, set `POSTGRES_PASSWORD` in your local `.env`, then run:

```bash
docker compose up -d --wait db
uv run --locked alembic upgrade head
```

Alembic applies the migrations and creates the `tickets` table. The API currently stores tickets in memory. PostgreSQL persistence is in progress.

## Tests and evaluation

```bash
uv run --locked ruff check .
uv run --locked pytest
uv run --locked python -m app.eval
```

The evaluation reports category and priority accuracy on 30 synthetic tickets. Select an Ollama model to evaluate its classification quality.
