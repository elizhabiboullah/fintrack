# FinTrack — Personal Finance Tracker (Django + DRF)

MVP personal finance tracker

## Tech Stack
- Django (backend, templates)
- Django REST Framework (API)
- SQLite (dev), PostgreSQL (prod)
- WhiteNoise (static), django-environ & dj-database-url

## Setup (Windows PowerShell)
```powershell
# 1) Create venv
py -m venv .venv

# 2) Install deps
.\.venv\Scripts\python -m pip install --upgrade pip
.\.venv\Scripts\python -m pip install -r requirements.txt

# 3) Create project (first-time only)
.\.venv\Scripts\python -m django startproject fintrack .
.\.venv\Scripts\python manage.py startapp accounts
.\.venv\Scripts\python manage.py startapp finance

# 4) Env file
cp .env.example .env  # or manually create .env from .env.example

# 5) Migrate & run
.\.venv\Scripts\python manage.py migrate
.\.venv\Scripts\python manage.py createsuperuser
.\.venv\Scripts\python manage.py runserver
```

## Environment Variables (.env)
See `.env.example`. Key vars:
- SECRET_KEY, DEBUG, ALLOWED_HOSTS, DATABASE_URL, EMAIL_*, TIME_ZONE, CURRENCY


## Deployment
- Docker + Render/Railway TODO: fix the docker file and commit
- Postgres via `DATABASE_URL`
- Collect static with WhiteNoise
