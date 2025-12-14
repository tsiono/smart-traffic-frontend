# Smart Traffic Management System – Sprint 0

This repository contains the initial scaffolding for the Smart Traffic Management System backend.

## Tech Stack (Sprint 0)

- Python 3.11
- FastAPI
- PostgreSQL
- SQLAlchemy
- Alembic
- Docker / Docker Compose

## Getting Started

1. Copy env example:

```bash
cp .env.example .env
```

2. Start the stack with Docker Compose:

```bash
docker-compose up --build
```

3. Access the API:

- Root: `http://localhost:8000/api/v1`
- Health check: `http://localhost:8000/api/v1/health/`

## Running Tests (without Docker)

```bash
cd backend
pip install -r requirements.txt
pytest
```
