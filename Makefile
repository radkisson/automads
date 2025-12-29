# Makefile for automads - Easy command management

.PHONY: help setup setup-dev run run-local test format lint clean docker-build docker-up docker-down verify health-check

# Default target
help:
	@echo "Available commands:"
	@echo "  setup        - Set up the project (install dependencies, create .env)"
	@echo "  setup-dev    - Set up for development (includes dev dependencies)"
	@echo "  verify       - Verify that setup is working correctly"
	@echo "  health-check - Check system health and Selenium connectivity"
	@echo "  run          - Run automation with Docker Compose"
	@echo "  run-local    - Run automation locally (requires local setup)"
	@echo "  test         - Run tests"
	@echo "  format       - Format code with black"
	@echo "  lint         - Run linting with flake8"
	@echo "  clean        - Clean up generated files"
	@echo "  docker-build - Build Docker images"
	@echo "  docker-up    - Start Docker services"
	@echo "  docker-down  - Stop Docker services"

# Setup commands
setup:
	@./setup.sh

setup-dev:
	@./setup.sh --dev

# Verification commands
verify:
	@./verify-setup.sh

health-check:
	@echo "🏥 Running health check..."
	@python3 health-check.py

# Run commands
run: docker-up
	@echo "🚀 Running automation with Docker..."
	@docker compose run --rm python

run-local:
	@echo "🚀 Running automation locally..."
	@if [ ! -d "venv" ]; then echo "❌ Virtual environment not found. Run 'make setup' first."; exit 1; fi
	@if [ ! -f ".env" ]; then echo "❌ .env file not found. Run 'make setup' first."; exit 1; fi
	@. venv/bin/activate && python main.py

# Development commands
test:
	@echo "🧪 Running tests..."
	@if [ ! -d "venv" ]; then echo "❌ Virtual environment not found. Run 'make setup-dev' first."; exit 1; fi
	@. venv/bin/activate && python -m pytest tests/ -v --cov=.

format:
	@echo "🎨 Formatting code..."
	@if [ ! -d "venv" ]; then echo "❌ Virtual environment not found. Run 'make setup-dev' first."; exit 1; fi
	@. venv/bin/activate && black .

lint:
	@echo "🔍 Running linter..."
	@if [ ! -d "venv" ]; then echo "❌ Virtual environment not found. Run 'make setup-dev' first."; exit 1; fi
	@. venv/bin/activate && flake8 *.py

# Docker commands
docker-build:
	@echo "🐳 Building Docker images..."
	@docker compose build

docker-up:
	@echo "🐳 Starting Docker services..."
	@docker compose up -d selenium
	@echo "⏳ Waiting for Selenium to be ready..."
	@sleep 5

docker-down:
	@echo "🐳 Stopping Docker services..."
	@docker compose down

# Cleanup
clean:
	@echo "🧹 Cleaning up..."
	@rm -rf __pycache__/
	@rm -rf *.pyc
	@rm -rf .pytest_cache/
	@rm -rf .coverage
	@rm -rf htmlcov/
	@rm -rf .mypy_cache/
	@rm -rf *.log