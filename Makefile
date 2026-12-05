.PHONY: install run migrate makemigrations shell superuser test lint format lint-fix

VENV_BIN := $(if $(wildcard .venv/bin/python),.venv/bin/,)

install:
	$(VENV_BIN)pip install --require-hashes -r requirements/dev.txt

run:
	$(VENV_BIN)python manage.py runserver

migrate:
	$(VENV_BIN)python manage.py migrate

makemigrations:
	$(VENV_BIN)python manage.py makemigrations

shell:
	$(VENV_BIN)python manage.py shell_plus

superuser:
	$(VENV_BIN)python manage.py createsuperuser

test:
	$(VENV_BIN)python manage.py test apps/

lint:
	$(VENV_BIN)ruff check .

format:
	$(VENV_BIN)ruff format .

lint-fix:
	$(VENV_BIN)ruff check . --fix
	$(VENV_BIN)ruff format .
