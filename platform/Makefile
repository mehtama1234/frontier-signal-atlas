.PHONY: dev seed test build
dev:
	docker compose up --build
seed:
	docker compose run --rm backend python -m app.db.seed_from_repos
test:
	docker compose run --rm backend pytest -v
build:
	docker compose build

