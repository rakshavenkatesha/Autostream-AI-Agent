# Makefile for AutoStream Agent

.PHONY: help install setup run demo test clean lint format

help:
	@echo "AutoStream Agent - Available Commands"
	@echo "====================================="
	@echo "make install    - Install dependencies"
	@echo "make setup      - Full setup (venv + install)"
	@echo "make run        - Run interactive agent"
	@echo "make demo       - Run demo conversation"
	@echo "make test       - Run tests"
	@echo "make lint       - Check code style"
	@echo "make format     - Format code"
	@echo "make clean      - Clean up cache files"

install:
	pip install -r requirements.txt

setup:
	python -m venv venv
	. venv/bin/activate && pip install -r requirements.txt
	cp .env.example .env
	@echo "✓ Setup complete! Now edit .env with your API key"

run:
	python -m agent.main

demo:
	python -m agent.main demo

test:
	pytest tests/ -v

lint:
	black --check agent/ utils/ tests/
	isort --check-only agent/ utils/ tests/

format:
	black agent/ utils/ tests/
	isort agent/ utils/ tests/

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".coverage" -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +

# Platform-specific setup
.PHONY: setup-windows setup-macos

setup-windows:
	python -m venv venv
	venv\Scripts\activate && pip install -r requirements.txt
	copy .env.example .env
	@echo "✓ Setup complete! Now edit .env with your API key"

setup-macos:
	python3 -m venv venv
	source venv/bin/activate && pip install -r requirements.txt
	cp .env.example .env
	@echo "✓ Setup complete! Now edit .env with your API key"
