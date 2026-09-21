#!/bin/sh
set -e

python manage.py migrate --noinput
python manage.py createcachetable
python manage.py collectstatic --noinput

exec gunicorn config.wsgi:application \
    --workers "${GUNICORN_WORKERS:-3}" \
    --bind 0.0.0.0:8000
