# Atajos para quien tenga make (Linux, macOS o WSL).
# En Windows sin make, usa los scripts equivalentes: npm run docker:up, etc.

.PHONY: up down logs iot db-start db-stop reset-db lint test check

up:        ## Levanta Redis, core-api y ai
	npm run docker:up

down:      ## Detiene los contenedores
	npm run docker:down

logs:      ## Muestra los logs en vivo
	npm run docker:logs

iot:       ## Arranca el simulador IoT
	npm run docker:iot

db-start:  ## Levanta Supabase local (CLI)
	npm run db:start

db-stop:   ## Detiene Supabase local
	npm run db:stop

reset-db:  ## Aplica migraciones y seed desde cero
	npm run db:reset

lint:      ## Lint de todo el monorepo (incluye import-linter)
	npm run lint

test:      ## Pruebas de todo el monorepo
	npm test

check:     ## Lint, tipos, pruebas y formato
	npm run check
