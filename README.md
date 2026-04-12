# Stem Separator

Web application for audio stem separation using Meta's Demucs model. Upload a music track and get separated stems (vocals, drums, bass, other).

## Prerequisites

- [Node.js](https://nodejs.org/) 20+
- [pnpm](https://pnpm.io/) 9+
- [Python](https://python.org/) 3.11+
- [uv](https://docs.astral.sh/uv/)
- [Docker](https://docker.com/) + Docker Compose

## Setup

```bash
# Start PostgreSQL + Redis
docker compose up -d

# Install all dependencies
make setup

# Run database migrations
make db-migrate
```

## Development

```bash
# Start everything (Docker services + frontend + backend + worker)
make dev

# Or run individually:
make dev-frontend   # React dev server at http://localhost:5173
make dev-backend    # FastAPI at http://localhost:8000
make dev-worker     # Celery worker
```

## Testing

```bash
make test           # Run all tests
make test-frontend  # Frontend tests only
make test-backend   # Backend tests only
```

## Linting

```bash
make lint
```

## Tech Stack

- **Frontend**: React 19, TypeScript, Vite, Tailwind CSS
- **Backend**: FastAPI, SQLAlchemy 2.0, Alembic, Celery
- **Infrastructure**: PostgreSQL 16, Redis 7, Docker Compose
- **ML Model**: Demucs (htdemucs)
