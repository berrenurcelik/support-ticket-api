# Support Ticket API

A FastAPI project for creating, listing, filtering, and classifying support tickets. Classification assigns a category and priority and generates a short summary.

## Run with Docker Compose

Requires Docker with Docker Compose. On a fresh clone, copy the configuration template:

```bash
cp .env.example .env
```

Set `POSTGRES_PASSWORD` in your local `.env`, then run:

```bash
docker compose up --build --wait
```

Compose starts PostgreSQL. The API container applies any pending database migrations before starting FastAPI. Open the [interactive API docs](http://127.0.0.1:8001/docs) to try the endpoints.

### Search the knowledge base

Start Ollama with `embeddinggemma` installed. Set `EMBEDDING_DOCKER_BASE_URL`
in `.env` to the address the API container can use to reach Ollama.

For Docker Desktop on macOS, use:

```dotenv
EMBEDDING_DOCKER_BASE_URL=http://host.docker.internal:11434
```

Leave `EMBEDDING_API_KEY` empty for local Ollama. After changing `.env`, run
`docker compose up --build --wait` to apply the new settings. Then import the
Markdown articles from your host machine:

```bash
uv run --locked python -m scripts.import_kb
```

Open [Swagger](http://127.0.0.1:8001/docs) and try `POST /knowledge/search`.
The response includes the matching passage and its source file.

## Run locally

Requires Python 3.12+, `uv`, and Docker with Docker Compose. On a fresh clone:

```bash
cp .env.example .env
uv sync --locked
```

Set `POSTGRES_PASSWORD` in your local `.env` and make sure Docker is running. Then start PostgreSQL, apply the migrations, and start the API:

```bash
docker compose up -d --wait db
uv run --locked alembic upgrade head
uv run --locked fastapi dev app/main.py
```

Tickets are stored in PostgreSQL and survive API restarts. Open the [interactive API docs](http://127.0.0.1:8000/docs) to try the endpoints.

The default configuration uses a fake classifier. To use Ollama, start it locally and set `LLM_PROVIDER=ollama` and `LLM_MODEL` to an installed model in `.env`.

## Tests and evaluation

```bash
uv run --locked ruff check .
uv run --locked pytest
uv run --locked python -m app.eval
```

The evaluation reports category and priority accuracy on 30 synthetic tickets. Select an Ollama model to evaluate its classification quality.