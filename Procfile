web: python manage.py migrate --settings=config.settings.production && gunicorn config.wsgi:application --workers 2 --bind 0.0.0.0:$PORT
