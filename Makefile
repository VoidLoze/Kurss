.PHONY: install install-dev test lint security check docker-up docker-down

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements.txt -r requirements-dev.txt

test:
	pytest -v --cov=gateway --cov-report=term-missing

lint:
	bandit -r gateway services -c pyproject.toml

security:
	pip-audit -r requirements.txt --cache-dir .pip-audit-cache

check: test lint security

docker-up:
	docker compose up --build -d

docker-down:
	docker compose down

docx:
	python scripts/generate_docx.py
