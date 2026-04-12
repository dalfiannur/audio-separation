.PHONY: setup dev dev-frontend dev-backend dev-worker db-migrate db-revision test test-frontend test-backend lint clean

setup:
	cd frontend && pnpm install
	cd backend && uv sync

dev:
	docker compose up -d
	$(MAKE) dev-frontend &
	$(MAKE) dev-backend &
	$(MAKE) dev-worker &
	wait

dev-frontend:
	cd frontend && pnpm dev

dev-backend:
	cd backend && uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

dev-worker:
	cd backend && TORCH_HOME=../models uv run celery -A app.worker.tasks worker --loglevel=info

db-migrate:
	cd backend && uv run alembic upgrade head

db-revision:
	cd backend && uv run alembic revision --autogenerate -m "$(MSG)"

test:
	$(MAKE) test-frontend
	$(MAKE) test-backend

test-frontend:
	cd frontend && pnpm test

test-backend:
	cd backend && uv run pytest

lint:
	cd frontend && pnpm lint
	cd backend && uv run ruff check .

clean:
	docker compose down -v
	rm -rf frontend/node_modules frontend/dist
	rm -rf backend/.venv
	rm -rf data/
