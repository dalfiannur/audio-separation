# Stem Separator Monorepo Design

## Context

Build a web application for audio stem separation — users upload a music track and receive separated stems (vocals, drums, bass, other) using Meta's Demucs ML model. The project needs a Node.js frontend and Python backend in a single monorepo.

## Architecture

Flat monorepo with two top-level projects, unified by a Makefile and Docker Compose.

```
stem-separator/
├── frontend/                # React 19 + Vite + TypeScript
│   ├── src/
│   │   ├── components/      # UI components
│   │   ├── hooks/           # Custom React hooks
│   │   ├── services/        # API client (fetch wrapper)
│   │   └── types/           # TypeScript types
│   ├── public/
│   ├── package.json
│   ├── tsconfig.json
│   ├── tailwind.config.ts
│   └── vite.config.ts
├── backend/                 # FastAPI + Python 3.11+
│   ├── app/
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── jobs.py      # Job CRUD + SSE endpoint
│   │   │   └── stems.py     # Stem download endpoints
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py    # Settings via pydantic-settings
│   │   │   └── deps.py      # Dependency injection (DB session, etc.)
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── job.py       # Job SQLAlchemy model
│   │   │   └── stem.py      # Stem SQLAlchemy model
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── job.py       # Job Pydantic schemas
│   │   │   └── stem.py      # Stem Pydantic schemas
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── separator.py # Demucs integration
│   │   │   └── storage.py   # StorageBackend ABC + LocalStorage
│   │   ├── worker/
│   │   │   ├── __init__.py
│   │   │   └── tasks.py     # Celery task for stem separation
│   │   └── main.py          # FastAPI app entry point
│   ├── alembic/             # Database migrations
│   │   ├── versions/
│   │   ├── env.py
│   │   └── alembic.ini
│   ├── tests/
│   ├── pyproject.toml       # uv-managed dependencies
│   └── .python-version
├── docker-compose.yml       # PostgreSQL 16 + Redis 7
├── Makefile                 # Unified dev commands
├── .gitignore
└── README.md
```

## Technology Stack

| Layer | Technology |
|-------|-----------|
| Frontend framework | React 19 + TypeScript |
| Build tool | Vite |
| Styling | Tailwind CSS |
| JS package manager | pnpm |
| Backend framework | FastAPI (async) |
| Python package manager | uv |
| ORM | SQLAlchemy 2.0 (async) |
| Migrations | Alembic |
| Database | PostgreSQL 16 |
| Task queue | Celery + Redis 7 |
| ML model | Demucs (htdemucs) |
| Containerization | Docker Compose (dev services) |

## Data Model

### Job

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Primary key |
| status | Enum | pending, processing, completed, failed |
| original_filename | String | User's uploaded filename |
| input_file_path | String | Path to stored upload |
| created_at | DateTime | Job creation time |
| completed_at | DateTime | Nullable, set on completion |
| error_message | Text | Nullable, set on failure |

### Stem

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Primary key |
| job_id | UUID | FK to Job |
| stem_type | Enum | vocals, drums, bass, other |
| file_path | String | Path to separated stem file |
| created_at | DateTime | Creation time |

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/jobs` | Upload audio file, create separation job |
| GET | `/api/jobs/{id}` | Get job status and stem metadata |
| GET | `/api/jobs/{id}/events` | SSE stream for real-time status updates |
| GET | `/api/jobs/{id}/stems/{stem_type}` | Download a specific stem |
| GET | `/api/jobs/{id}/stems/download` | Download all stems as zip |

## Data Flow

1. User drops audio file on upload page
2. Frontend `POST /api/jobs` with multipart form data
3. Backend saves file to local storage, creates Job record (status: pending), returns job ID
4. Backend dispatches Celery task with job ID
5. Frontend opens SSE connection to `/api/jobs/{id}/events`
6. Celery worker updates Job status to `processing`, runs Demucs
7. Demucs outputs 4 stem files; worker creates Stem records, moves files to storage
8. Worker updates Job status to `completed`
9. SSE pushes status change to frontend
10. Frontend displays audio players for each stem with download buttons

## Storage Design

Abstract `StorageBackend` interface:
- `save(file, path) -> str` — store file, return path/key
- `get(path) -> BinaryIO` — retrieve file
- `delete(path) -> None` — remove file

Implementations:
- `LocalStorage` — writes to `data/` directory (now)
- `S3Storage` — writes to S3-compatible bucket (later)

Config selects the backend via environment variable.

## Frontend Pages

1. **Upload page** (`/`): Drag-and-drop zone, file type/size validation, upload button
2. **Processing page** (`/jobs/{id}`): Progress indicator, SSE-driven status, stem names appearing as they complete
3. **Results page** (same URL, after completion): Audio waveform player per stem, individual download buttons, "Download All" zip button

## Docker Compose (Local Dev)

```yaml
services:
  postgres:
    image: postgres:16
    ports: ["5432:5432"]
    environment:
      POSTGRES_DB: stem_separator
      POSTGRES_USER: dev
      POSTGRES_PASSWORD: dev
    volumes: ["pgdata:/var/lib/postgresql/data"]

  redis:
    image: redis:7
    ports: ["6379:6379"]

volumes:
  pgdata:
```

Frontend (`pnpm dev`) and backend (`uvicorn`/`celery worker`) run natively for fast iteration.

## Makefile Commands

- `make setup` — install all dependencies (pnpm install + uv sync)
- `make dev` — start Docker services + frontend + backend + celery worker
- `make dev-frontend` — start frontend only
- `make dev-backend` — start backend + celery worker only
- `make db-migrate` — run Alembic migrations
- `make db-revision MSG="..."` — create new migration
- `make test` — run all tests
- `make test-frontend` — frontend tests
- `make test-backend` — backend tests
- `make lint` — lint both projects
- `make clean` — stop services, clean artifacts

## Verification

1. Run `make setup` and confirm no errors
2. Run `make dev` and verify:
   - Frontend loads at `http://localhost:5173`
   - Backend responds at `http://localhost:8000/docs` (Swagger UI)
   - PostgreSQL is accessible
   - Redis is accessible
3. Upload a small audio file and verify the full flow: upload -> job creation -> processing -> stem download
4. Run `make test` and confirm all tests pass
5. Run `make lint` and confirm no lint errors
