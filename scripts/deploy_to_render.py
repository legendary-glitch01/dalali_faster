"""
Deploy helper for Render.

Usage (PowerShell):
  $env:RENDER_API_KEY = 'REPLACE_WITH_YOUR_KEY'
  python scripts\deploy_to_render.py

This script will attempt to create a managed Postgres DB and a web service
for the repo 'legendary-glitch01/dalali_faster'. It will not print your
API key. If an object already exists this script will show its details
and skip creation.

Note: If the Render API schema changes or the account does not have
sufficient permissions, the script will print the API response and exit.
"""

import os
import sys
import requests
import json

RENDER_API_KEY = os.environ.get('RENDER_API_KEY')
if not RENDER_API_KEY:
    print('ERROR: RENDER_API_KEY not found in environment. Set it and re-run.')
    print('PowerShell example:')
    print("  $env:RENDER_API_KEY = 'YOUR_KEY'")
    sys.exit(1)

headers = {
    'Authorization': f'Bearer {RENDER_API_KEY}',
    'Content-Type': 'application/json'
}
BASE = 'https://api.render.com/v1'
REPO = 'legendary-glitch01/dalali_faster'
SERVICE_NAME = 'dalali-faster'
DB_NAME = 'dalali-faster-db'

session = requests.Session()
session.headers.update(headers)

def find_service_by_name(name):
    r = session.get(BASE + '/services')
    if r.status_code != 200:
        print('Failed to list services:', r.status_code, r.text)
        return None
    for s in r.json():
        if s.get('name') == name:
            return s
    return None

def create_service():
    existing = find_service_by_name(SERVICE_NAME)
    if existing:
        print('Service already exists:', existing.get('id'))
        return existing

    payload = {
        'name': SERVICE_NAME,
        'repo': REPO,
        'branch': 'main',
        'type': 'web_service',
        'env': 'python',
        'plan': 'starter',
        'region': 'oregon',
        'buildCommand': 'pip install -r requirements.txt',
        'startCommand': 'gunicorn core.wsgi:application --bind 0.0.0.0:$PORT',
        'autoDeploy': True
    }

    r = session.post(BASE + '/services', json=payload)
    if r.status_code not in (200, 201):
        print('Failed to create service:', r.status_code)
        print(r.text)
        return None
    print('Service created')
    return r.json()


def find_database_by_name(name):
    r = session.get(BASE + '/databases')
    if r.status_code != 200:
        print('Failed to list databases:', r.status_code, r.text)
        return None
    for d in r.json():
        if d.get('name') == name:
            return d
    return None


def create_database():
    existing = find_database_by_name(DB_NAME)
    if existing:
        print('Database already exists:', existing.get('id'))
        return existing

    payload = {
        'name': DB_NAME,
        'plan': 'starter',
        'region': 'oregon'
    }
    # Render API historically exposes multiple database endpoints; try /databases
    r = session.post(BASE + '/databases', json=payload)
    if r.status_code not in (200, 201):
        print('Failed to create database:', r.status_code)
        print(r.text)
        return None
    print('Database created')
    return r.json()


def get_database_connection_info(db_id):
    r = session.get(BASE + f'/databases/{db_id}')
    if r.status_code != 200:
        print('Failed to query database:', r.status_code, r.text)
        return None
    data = r.json()
    # Render may not expose connection string in this endpoint; try connectionInfo
    r2 = session.get(BASE + f'/databases/{db_id}/connectionInfo')
    if r2.status_code == 200:
        return r2.json()
    return data


if __name__ == '__main__':
    print('Checking Render credentials...')
    svc = find_service_by_name(SERVICE_NAME)
    if svc:
        print('Found existing service:', svc.get('id'))
    else:
        svc = create_service()
        if not svc:
            print('\nService creation failed. If the script cannot create the service, connect the repo manually in the Render dashboard using the provided `render.yaml` or the UI.')
            sys.exit(1)

    db = find_database_by_name(DB_NAME)
    if db:
        print('Found existing database:', db.get('id'))
    else:
        db = create_database()
        if not db:
            print('\nDatabase creation failed. You can create a managed Postgres in the Render UI and then set `DATABASE_URL` in the Service env vars.')

    if db:
        info = get_database_connection_info(db.get('id'))
        print('\nDatabase info (partial):')
        for k in ('id','name'):
            print(' ', k, db.get(k))
        if isinstance(info, dict):
            keys = [k for k in ('host','port','database','user','password','connectionString') if k in info]
            for k in keys:
                print(' ', k, info.get(k))
            if 'connectionString' in info:
                print('\nYou can set DATABASE_URL in Render to this connection string.')

    # Final instructions
    print('\nIf the service was created successfully, Render will start a deploy. Use the Render dashboard to add the following environment variables in the Service settings:')
    print('  - DJANGO_SECRET_KEY (set to a secure random string)')
    print('  - DJANGO_DEBUG = False')
    print('  - DJANGO_ALLOWED_HOSTS = dalali-faster.onrender.com')
    print('  - CSRF_TRUSTED_ORIGINS = https://dalali-faster.onrender.com')
    print('  - GEMINI_API_KEY = <your gemini key>')
    print('  - If DATABASE_URL is not set automatically, set it to the DB connection string above.')

    print('\nAfter env vars are set, open the Service > Shell in Render and run:')
    print('\n  python manage.py migrate')
    print('  python manage.py collectstatic --noinput\n')

    print('Deployment helper finished. If you want, share when Render reports the deploy URL and I will validate the site and AI endpoints for you.')
