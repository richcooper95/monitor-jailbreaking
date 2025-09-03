.PHONY: help venv install dev activate test lint format clean

help:		## Show this help message
	@echo 'Usage: make [target] ...'
	@echo ''
	@echo 'Targets:'
	@egrep '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-12s %s\n", $$1, $$2}'

venv:		## Create/sync virtual environment and show activation
	uv sync
	@echo "✅ Virtual environment ready!"
	@echo "   Location: .venv/"
	@echo ""
	@echo "🚀 To activate the virtual environment, run:"
	@echo "   source .venv/bin/activate"
	@echo ""
	@echo "   Or use uv commands directly:"
	@echo "   uv run <command>"
	@echo ""
	@echo "📋 Quick copy-paste activation:"
	@echo "   source .venv/bin/activate && echo '✅ Virtual environment activated!'"

install:	## Install the project dependencies
	uv sync

dev:		## Install development dependencies and show activation
	uv sync --extra dev
	@echo "✅ Development environment ready!"
	@echo "   Includes: pytest, black, ruff, mypy + core dependencies"
	@echo ""
	@echo "🚀 To activate the virtual environment, run:"
	@echo "   source .venv/bin/activate"
	@echo ""
	@echo "   Or use uv commands directly:"
	@echo "   uv run <command>"
	@echo ""
	@echo "📋 Quick copy-paste activation:"
	@echo "   source .venv/bin/activate && echo '✅ Development environment activated!'"

activate:	## Show activation command (use with: eval \$(make activate))
	@echo "source .venv/bin/activate && echo '✅ Virtual environment activated!'"

test:		## Run tests
	uv run pytest

lint:		## Run linting checks
	uv run ruff check .
	uv run mypy monitor_jailbreaking

format:		## Format code with black and ruff
	uv run ruff format .
	uv run black .

format-check:	## Check if code is properly formatted
	uv run ruff format --check .
	uv run black --check .

clean:		## Clean build artifacts
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	find . -type d -name __pycache__ -delete
	find . -type f -name "*.pyc" -delete

examples:	## Create example transcript variants
	uv run python scripts/create_examples.py

cli-help:	## Show CLI help
	uv run monitor --help

list-transcripts:	## List available transcripts
	uv run monitor --list-transcripts

list-prompts:		## List available prompts
	uv run monitor --list-prompts

run-module:		## Run as Python module (equivalent to monitor command)
	uv run python -m monitor_jailbreaking --help
