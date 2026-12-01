#!/bin/sh
# this runs every time the container starts, order matters

set -e  # stop everything if any command fails

# print some info so i can see whats happening in the logs
echo "========================================="
echo ">>> Container started at: $(date)"
echo ">>> Environment check:"
echo "    PORT=${PORT}"
echo "    DEBUG=${DEBUG}"
echo "    ALLOWED_HOSTS=${ALLOWED_HOSTS}"
echo "    POSTGRES_HOST=${POSTGRES_HOST}"
echo "    POSTGRES_PORT=${POSTGRES_PORT}"
echo "    POSTGRES_DB=${POSTGRES_DB}"
echo "========================================="

# step 1 - wait for the database to be ready before doing anything
# sometimes the db takes a few seconds to start and django crashes if it connects too early
echo ">>> Step 1: Waiting for DB..."
/scripts/wait_psql.sh
echo ">>> DB is ready."

# step 2 - gather all css/js/images into one folder so they can be served
echo ">>> Step 2: Collecting static files..."
python manage.py collectstatic --noinput --clear
echo ">>> Static files collected."

# step 3 - apply any database changes i made to my models
echo ">>> Step 3: Running migrate..."
python manage.py migrate --noinput
echo ">>> Migrations done."

# step 4 - create my admin account automatically
# the || part means if it fails just keep going, probably already exists
echo ">>> Step 4: Creating superuser (errors are OK here)..."
python manage.py createsuperuser --noinput 2>&1 || echo ">>> Superuser already exists or skipped."

# step 5 - start the actual web server
# gunicorn is the production server, never use runserver in production
echo ">>> Step 5: Starting gunicorn on port ${PORT:-8000}..."
exec gunicorn project.wsgi:application \
  --bind "0.0.0.0:${PORT:-8000}" \
  --workers 2 \
  --timeout 120 \
  --log-level debug \
  --access-logfile - \
  --error-logfile -