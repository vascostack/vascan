.PHONY: install dev test lint fmt build clean

install:
	pip install -e .

dev:
	pip install -e ".[dev]"

test:
	pytest

lint:
	ruff check src tests

fmt:
	ruff format src tests

build:
	python -m build

clean:
	rm -rf dist build *.egg-info .pytest_cache .coverage htmlcov