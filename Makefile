.PHONY: init install dev test lint format typecheck clean all

PYTHON := python3.13
VENV := .venv
BIN := $(VENV)/bin

# Default target
all: init lint typecheck test

# Create virtual environment and install in editable mode
init: $(VENV)/bin/activate

$(VENV)/bin/activate:
	$(PYTHON) -m venv $(VENV)
	$(BIN)/pip install --upgrade pip
	$(BIN)/pip install -e ".[dev]"
	@echo "\n Environment ready. Run: source $(VENV)/bin/activate"

# Install package only (no dev deps)
install:
	$(BIN)/pip install -e .

# Install with dev dependencies
dev:
	$(BIN)/pip install -e ".[dev]"

# Run tests
test:
	$(BIN)/pytest -v

# Run linter
lint:
	$(BIN)/ruff check .

# Format code
format:
	$(BIN)/ruff format .
	$(BIN)/ruff check --fix .

# Run type checker
typecheck:
	$(BIN)/mypy diarizeit

# Clean build artifacts
clean:
	rm -rf build/ dist/ *.egg-info/
	rm -rf .pytest_cache/ .mypy_cache/ .ruff_cache/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete

# Remove virtual environment
distclean: clean
	rm -rf $(VENV)
