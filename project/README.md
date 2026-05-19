# RideEG Backend

Multi-tenant ride-hailing API built with Django 4.2 + django-tenants + Channels.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements/base.txt
cp .env.example .env
# Edit .env with your database settings
python manage.py migrate_schemas --shared
python manage.py seed
daphne -b 0.0.0.0 -p 8000 config.asgi:application
```

## Demo Credentials

- Admin: admin@rideg.com / admin123
- Rider: rider@rideg.com / rider123
- Driver: driver@rideg.com / driver123
