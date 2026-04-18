.PHONY: install run migrate makemigrations shell superuser test

install:
	pip install -r requirements/development.txt

run:
	python manage.py runserver

migrate:
	python manage.py migrate

makemigrations:
	python manage.py makemigrations

shell:
	python manage.py shell_plus

superuser:
	python manage.py createsuperuser

test:
	python manage.py test apps/
