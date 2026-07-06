# PulseNotify

A flight price monitoring service built with Django, DRF, Celery, Redis, and PostgreSQL.

## Prerequisites

- Docker and Docker Compose
- Python 3.11+
- Virtual environment

## Setup

1. **Start the database and cache (PostgreSQL & Redis):**
   ```bash
   docker compose up -d
   ```

2. **Setup virtual environment and install dependencies:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Run database migrations:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

4. **Run tests:**
   ```bash
   python manage.py test
   ```

## Running the Application

You need three terminal windows to run the service completely:

**Terminal 1 (Django Server):**
```bash
source venv/bin/activate
python manage.py runserver
```

**Terminal 2 (Celery Worker):**
```bash
source venv/bin/activate
celery -A pulse_project worker --loglevel=info
```

**Terminal 3 (Celery Beat):**
```bash
source venv/bin/activate
celery -A pulse_project beat --loglevel=info
```
