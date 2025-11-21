.PHONY: help format lint check install clean test

help:
	@echo "Available commands:"
	@echo "  make install   - Install dependencies"
	@echo "  make format    - Format code with Black"
	@echo "  make lint      - Run Flake8 linter"
	@echo "  make check     - Run format check and lint"
	@echo "  make clean     - Remove Python artifacts"
	@echo "  make run       - Run Flask app locally"
	@echo "  make docker    - Start Docker containers"

install:
	pip install -r requirements.txt

format:
	python -m black .

lint:
	flake8

check:
	black --check .
	flake8

clean:
	find . -type f -name '*.pyc' -delete
	find . -type d -name '__pycache__' -delete
	find . -type d -name '*.egg-info' -exec rm -rf {} +
	rm -rf build dist .pytest_cache .coverage

run:
	python run.py

docker:
	docker-compose up --build
