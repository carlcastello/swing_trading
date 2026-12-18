.DEFAULT_GOAL := no-default

.PHONY: no-default docker-build docker-up docker-down docker-shell

no-default:
	@echo "Specify a target: docker-build, docker-up, docker-down, or docker-shell"
	@exit 2

docker-build:
	docker compose build

docker-up:
	docker compose up --build --detach

docker-down:
	docker compose down

docker-shell:
	docker compose exec web /bin/sh
