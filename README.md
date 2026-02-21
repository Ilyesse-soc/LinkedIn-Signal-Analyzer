# LinkedIn Signal Analyzer — Career Insights AI

Application web "production-style" qui analyse un profil LinkedIn (texte collé ou JSON), détecte des signaux de carrière (forces/faiblesses), calcule des scores transparents, propose des recommandations et des réécritures, et persiste les analyses dans MySQL.

## Stack
- Backend: Python 3.11, FastAPI, Pydantic v2, SQLAlchemy 2.x, Alembic, MySQL 8, Redis
- NLP: spaCy, sentence-transformers
- Frontend: React + Vite (TypeScript)
- DevOps: Docker, Docker Compose, GitHub Actions

## Démarrage
1. Copier la config:
   - `cp .env.example .env` (ou créer `.env` sur Windows)
2. Lancer:
   - `docker-compose up --build`
3. Ouvrir:
   - Frontend: http://localhost:5173
   - API: http://localhost:8000/docs

## Endpoints
- `POST /api/analyze`
- `GET /api/analyses`
- `GET /api/analyses/{id}`

## Notes confidentialité
- L’API stocke un hash du profil (`profile_hash`) et des sections normalisées.
- Le backend applique une redaction basique (emails / téléphones / URLs) avant persistance.

## Export
Le frontend permet d’exporter:
- JSON (réponse API)
- Markdown (rapport synthétique)
