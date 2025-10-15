# Hotel Booking Backend (Django + DRF)

This repository is a **ready-to-run** backend for an online hotel booking and management system (SQLite DB).
It implements:
- Users & roles (Admin, Staff, Guest)
- Rooms, Reservations, Optional Services, Payments
- JWT authentication (SimpleJWT)
- Swagger API docs (drf-yasg)
- Redis caching config (for frequently requested endpoints)
- Celery + Redis scaffolding for background notifications
- Custom permissions
- Signals that auto-update room availability based on reservation changes
- Recommendation endpoint (simple heuristic — placeholder for AI integration)
- Dockerfile & docker-compose.yml (includes Redis and Celery)

## Quick start (local, Docker)

1. Install Docker & docker-compose.
2. Copy `.env.example` -> `.env` and edit if needed.
3. Build and run:
```bash
docker-compose up --build
```
4. Apply migrations and create superuser:
```bash
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
```
5. Open API docs:

- Swagger: http://localhost:8000/swagger/
- ReDoc: http://localhost:8000/redoc/

## Notes
- Database: SQLite (file `db.sqlite3`) as requested.
- Email backend is console by default (for easy testing).
- SMS sending is a placeholder function — replace with a provider integration.
- AI recommendation is a simple heuristic endpoint that you can later replace with an actual ML model or external AI API.



## Celery Beat & SMS reminders
- Celery beat is configured to run every hour and enqueue reminders for reservations starting ~24 hours ahead.
- To enable SMS sending, set `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, and `TWILIO_FROM_NUMBER` in your `.env` and add `phone_number` to users.
- If Twilio is not configured, SMS actions will print to console as placeholders.
