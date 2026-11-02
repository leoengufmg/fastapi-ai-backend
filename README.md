# FastAPI AI Platform (Portfolio)

The repository also contains the [Python Data Quality Framework](python-data-quality-framework/README.md), a standalone CLI project with dataset validation, comparison, tests, and its own CI workflow.

A portfolio-ready backend project showcasing FastAPI, JWT auth, and a mock LLM feature with optional AWS Bedrock integration.

## Features
- FastAPI REST API with versioned routes
- JWT auth: register, login, refresh, and protected `me`
- SQLAlchemy ORM (SQLite by default, Postgres-ready)
- LLM endpoint with prompt templates and Bedrock stub
- Docker + Compose for local dev
- Basic tests and linting

## Quick Start

### Local (venv)
```bash
cd backend
python -m venv .venv
. .venv/Scripts/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open: `http://localhost:8000/v1/health`

### Docker
```bash
docker compose up --build
```

## API Examples

### Register
```bash
curl -X POST http://localhost:8000/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"me@example.com","password":"pass123"}'
```

### Login
```bash
curl -X POST http://localhost:8000/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"me@example.com","password":"pass123"}'
```

### LLM (mock)
```bash
curl -X POST http://localhost:8000/v1/llm/complete \
  -H "Content-Type: application/json" \
  -d '{"prompt":"summarize this feature", "template":"system"}'
```

## Configuration
Copy `.env.example` to `.env` in `backend/`.

Key variables:
- `SECRET_KEY`
- `DATABASE_URL`
- `LLM_PROVIDER` (mock | bedrock)
- `BEDROCK_LIVE` (true/false)
- `BEDROCK_MODEL_ID`
- `AWS_REGION`

## Notes
- The Bedrock integration is intentionally minimal; swap in your model-specific payload.
- For production-grade auth, plan to integrate Cognito.

## Tests
```bash
cd backend
pytest
```

## Migrations (Alembic)
```bash
cd backend
alembic upgrade head
```
