# Agentic Note Assistant

FastAPI project providing an AI-powered note assistant. Users interact via natural language; a LangChain agent uses tools to create, search, update, and delete notes and tags on their behalf.

## Features

- Natural language interface: ask in plain English (e.g. "Create a note called Meeting with content Discuss timeline")
- LangChain agent with OpenAI, bound to note/tag tools
- Tools: create note, search notes, get note, update note, delete note, create tag, attach tag to note, list tags
- Async SQLAlchemy/SQLModel with PostgreSQL
- Request-level logging + file logging (`logs/app.log`)
- Global 500 handler with safe client response
- Async pytest test suite for agent tools
- Alembic migrations

## Tech Stack

- FastAPI
- LangChain OpenAI + LangChain Core
- SQLModel + SQLAlchemy Async
- PostgreSQL + asyncpg
- Alembic
- Pytest + pytest-asyncio + httpx

## Project Structure

```text
AgenticNoteAssistant/
├── app/
│   ├── agent/
│   │   ├── agent_service.py
│   │   ├── routes.py
│   │   └── tools.py
│   ├── alembic/
│   ├── auth.py
│   ├── database.py
│   ├── db_crud.py
│   ├── db_models.py
│   ├── logging_config.py
│   └── schemas.py
├── tests/
│   ├── conftest.py
│   └── test_tools.py
├── logs/
│   └── app.log
├── docker-compose.yml
├── pyproject.toml
├── main.py
└── README.md
```

## Setup

### 1) Create and activate virtual environment

```bash
uv sync
```

Or with pip:

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
source .venv/bin/activate # Linux/macOS
pip install -e .
```

### 2) Start PostgreSQL (Docker)

```bash
docker compose up -d
```

Default from `docker-compose.yml`:

- DB: `notesdb`
- User: `postgres`
- Password: `password`
- Port: `5432`

### 3) Configure `.env`

```env
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/notesdb
OPENAI_API_KEY=sk-your-openai-api-key
```

Optional: `OPENAI_MODEL` (default: `gpt-4o-mini`). Example: `OPENAI_MODEL=gpt-4o`

### 4) Run API

```bash
uv run uvicorn main:app --reload
```

Or with venv activated:

```bash
uvicorn main:app --reload
```

- Swagger UI: `http://127.0.0.1:8000/docs`

## API Endpoints

### Agent

| Method | Endpoint     | Description                                                |
|--------|--------------|------------------------------------------------------------|
| POST   | `/agent/ask` | Ask the note assistant in natural language (requires `OPENAI_API_KEY`) |

Request body:

```json
{
  "message": "Create a note titled Workout with content Go running tomorrow"
}
```

Response:

```json
{
  "response": "Note created with id 1: Workout"
}
```

## Example Requests

Ask the agent to create a note:

```bash
curl -X POST "http://127.0.0.1:8000/agent/ask" \
  -H "Content-Type: application/json" \
  -d "{\"message\":\"Create a note called Meeting with content Discuss Q1 timeline\"}"
```

Search notes:

```bash
curl -X POST "http://127.0.0.1:8000/agent/ask" \
  -H "Content-Type: application/json" \
  -d "{\"message\":\"Search for notes about meeting\"}"
```

Update and tag a note:

```bash
curl -X POST "http://127.0.0.1:8000/agent/ask" \
  -H "Content-Type: application/json" \
  -d "{\"message\":\"Add tag work to note 1\"}"
```

## Logging

- Console logs are enabled.
- File logs are written to `logs/app.log`.
- Rotating file handler keeps up to 3 backup files.

## Tests

Run all tests:

```bash
pytest -q
```

Run coverage:

```bash
pytest --cov=app --cov=main --cov-report=term-missing -q
```

## Notes

- Auth is placeholder: `user_id=1` dependency in `auth.py`.
