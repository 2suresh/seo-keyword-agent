.PHONY: install dev lint format test run clean

install:
	python -m venv .venv && . .venv/bin/activate && pip install -e ".[dev]"

dev:
	. .venv/bin/activate && uvicorn keywordsmith.api.main:app --reload --host 0.0.0.0 --port 8000

run:
	. .venv/bin/activate && uvicorn keywordsmith.api.main:app --host 0.0.0.0 --port 8000

lint:
	. .venv/bin/activate && ruff check src tests

format:
	. .venv/bin/activate && ruff format src tests && ruff check --fix src tests

test:
	. .venv/bin/activate && pytest -q

clean:
	rm -rf .pytest_cache .ruff_cache **/__pycache__ data/chroma
