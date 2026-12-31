.PHONY: data install dev-backend dev-frontend test lint format evals check

install:
	cd backend && uv sync
	cd frontend && npm ci

dev-backend:
	cd backend && uv run sdc-api

dev-frontend:
	cd frontend && npm run dev

lint:
	cd backend && uv run ruff check . && uv run ruff format --check .
	cd frontend && npm run lint && npm run typecheck

format:
	cd backend && uv run ruff format . && uv run ruff check --fix .

test:
	cd backend && uv run pytest
	cd frontend && npm test

evals:
	cd backend && uv run python evals/run_evals.py

check: lint test evals

data:
	cd backend && uv run sdc-datagen
