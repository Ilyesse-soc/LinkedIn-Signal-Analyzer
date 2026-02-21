.PHONY: up down logs fmt lint test migrate

up:
	docker-compose up --build

down:
	docker-compose down -v

logs:
	docker-compose logs -f --tail=200

migrate:
	docker-compose run --rm backend alembic upgrade head

fmt:
	docker-compose run --rm backend ruff format .

lint:
	docker-compose run --rm backend ruff check .
	docker-compose run --rm frontend npm run lint

test:
	docker-compose run --rm backend pytest -q
