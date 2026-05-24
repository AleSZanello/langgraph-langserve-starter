.PHONY: install run dev test lint clean

install:
	pip install -e ".[dev]"

run:
	uvicorn app.server:app --host 0.0.0.0 --port 8000

dev:
	uvicorn app.server:app --reload --host 0.0.0.0 --port 8000

test:
	pytest -v

lint:
	ruff check .

format:
	ruff format .

clean:
	rm -rf __pycache__ .pytest_cache .ruff_cache *.egg-info dist build
	find . -type d -name __pycache__ -exec rm -rf {} +
	rm -f checkpoints.sqlite checkpoints.sqlite-journal
