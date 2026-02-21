FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update \
  && apt-get install -y --no-install-recommends build-essential curl bash \
  && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir poetry==1.8.3

COPY pyproject.toml /app/pyproject.toml

RUN poetry config virtualenvs.create false \
  && poetry install --no-interaction --no-ansi --no-root

# Optional (best effort): small spaCy model
RUN python -m spacy download en_core_web_sm || true

COPY alembic /app/alembic
COPY alembic.ini /app/alembic.ini
COPY app /app/app

RUN chmod +x /app/app/start.sh

EXPOSE 8000

CMD ["bash", "/app/app/start.sh"]
