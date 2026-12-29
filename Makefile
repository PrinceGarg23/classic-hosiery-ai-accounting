# Convenience commands. Run from the repository root.
.PHONY: install dev seed test lint format

install:
	cd backend && python -m pip install -r requirements-dev.txt

dev:
	cd backend && uvicorn app.main:app --reload --port 8000

seed:
	cd backend && python -m app.seed

test:
	cd backend && python -m pytest

lint:
	cd backend && python -m ruff check app tests

format:
	cd backend && python -m ruff format app tests
