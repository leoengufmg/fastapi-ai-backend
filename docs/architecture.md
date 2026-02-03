# Architecture Overview

## Services
- FastAPI app exposing REST endpoints under `/v1`
- Auth service with JWT access/refresh tokens
- LLM service with template-driven prompts and optional Bedrock integration

## Data
- SQLAlchemy ORM with a single `users` table
- `DATABASE_URL` controls the backend store (SQLite by default)

## Deployment
- Containerized via Docker
- Intended for ECS + RDS in production
- Compose file included for local PostgreSQL