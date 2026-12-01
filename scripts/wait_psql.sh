#!/bin/sh
echo ">>> Checking database connection..."
python -c "
import os, time, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'project.settings')
django.setup()
from django.db import connections
retries = 10
for i in range(retries):
    try:
        connections['default'].ensure_connection()
        print('Database connection successful.')
        break
    except Exception as e:
        print(f'Attempt {i+1}/{retries} failed: {e}')
        time.sleep(3)
else:
    print('Could not connect to database. Exiting.')
    exit(1)
"