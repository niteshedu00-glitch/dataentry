# DataDesk — Django + PostgreSQL data entry & management app

Features: register/login/logout, dashboard (totals, status counts, monthly chart, top categories),
records CRUD with search/filter/pagination, categories CRUD, CSV export, per-user data isolation, Django admin.

## Run with Docker (recommended)
    cp .env.example .env        # then edit SECRET_KEY, DB_PASSWORD, ALLOWED_HOSTS
    docker compose up -d --build
    docker compose exec web python manage.py createsuperuser
Open http://localhost:8000  (for plain-HTTP local testing set DJANGO_SSL_REDIRECT=False in .env;
in real production keep it True behind an HTTPS proxy such as Nginx/Caddy.)

## Run locally without Docker
    python -m venv venv && source venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env        # set DJANGO_DEBUG=True and DB_* values; create the Postgres database first
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver

## Tests
    python manage.py test        # needs a Postgres DB, or: USE_SQLITE=1 python manage.py test

## Production checklist
- Strong DJANGO_SECRET_KEY, DJANGO_DEBUG=False, correct ALLOWED_HOSTS and CSRF_TRUSTED_ORIGINS
- HTTPS termination (Nginx/Caddy/cloud load balancer) forwarding X-Forwarded-Proto
- Regular PostgreSQL backups (pg_dump) and a non-default DB password
- Static files are served by WhiteNoise; run `collectstatic` on deploy (Docker CMD does this)
