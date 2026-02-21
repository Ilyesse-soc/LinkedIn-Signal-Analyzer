# Backend

FastAPI + SQLAlchemy + Alembic + MySQL + Redis.

## Local (Docker)
Depuis la racine du repo:
- `docker-compose up --build`

## Migrations
- `docker-compose run --rm backend alembic upgrade head`
