.PHONY: all install uninstall develop build clean test lint

PACKAGE = lazy-snapper

all: install

install:
	pip install .

develop:
	pip install -e .

uninstall:
	pip uninstall $(PACKAGE) -y

build:
	python -m build

clean:
	rm -rf dist/ build/ *.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name '*.pyc' -delete

test:
	python -m pytest -v

lint:
	python -m ruff check src/ tests/
	python -m mypy src/

reinstall: uninstall install
