.PHONY: help up up-build down restart logs logs-api logs-db bash shell migrate makemigrations createsuperuser clean build-widget

# Variables
COMPOSE = docker-compose
API_CONTAINER = api
DB_CONTAINER = db

# Comando por defecto
help:
	@echo "Comandos disponibles:"
	@echo "  make up          - Levantar todos los servicios (sin rebuild)"
	@echo "  make up-build     - Levantar todos los servicios (con rebuild)"
	@echo "  make down         - Detener y eliminar contenedores"
	@echo "  make restart      - Reiniciar todos los servicios"
	@echo "  make logs         - Ver logs de todos los servicios"
	@echo "  make logs-api     - Ver logs solo de la API"
	@echo "  make logs-db      - Ver logs solo de la base de datos"
	@echo "  make bash         - Entrar al bash del contenedor de la API"
	@echo "  make shell        - Entrar al shell de Django (python manage.py shell)"
	@echo "  make migrate      - Ejecutar migraciones de Django"
	@echo "  make makemigrations - Crear migraciones de Django"
	@echo "  make createsuperuser - Crear superusuario de Django"
	@echo "  make build-widget - Compilar el widget"
	@echo "  make clean        - Detener contenedores y eliminar volúmenes"

# Levantar servicios sin rebuild
up:
	$(COMPOSE) up -d

# Levantar servicios con rebuild
up-build:
	$(COMPOSE) up -d --build

# Detener y eliminar contenedores
down:
	$(COMPOSE) down

# Detener y eliminar contenedores con volúmenes
down-volumes:
	$(COMPOSE) down -v

# Reiniciar servicios
restart:
	$(COMPOSE) restart

# Ver logs de todos los servicios
logs:
	$(COMPOSE) logs -f

# Ver logs solo de la API
logs-api:
	$(COMPOSE) logs -f $(API_CONTAINER)

# Ver logs solo de la base de datos
logs-db:
	$(COMPOSE) logs -f $(DB_CONTAINER)

# Entrar al bash del contenedor de la API
bash:
	$(COMPOSE) exec $(API_CONTAINER) bash

# Entrar al shell de Django
shell:
	$(COMPOSE) exec $(API_CONTAINER) python manage.py shell

# Ejecutar migraciones
migrate:
	$(COMPOSE) exec $(API_CONTAINER) python manage.py migrate

# Crear migraciones
makemigrations:
	$(COMPOSE) exec $(API_CONTAINER) python manage.py makemigrations

# Crear superusuario
createsuperuser:
	$(COMPOSE) exec $(API_CONTAINER) python manage.py createsuperuser

# Reset completo de base de datos (limpia, migra, crea superusuario e inserta datos)
reset-db:
	$(COMPOSE) exec $(API_CONTAINER) python manage.py reset_db --no-input

# Crear datos iniciales
init-data:
	$(COMPOSE) exec $(API_CONTAINER) python manage.py create_initial_data

# Compilar el widget
build-widget:
	cd widget-superfintech && npm install && npm run build

# Levantar widget en modo desarrollo (Vite)
widget-dev:
	$(COMPOSE) up -d widget-dev

# Ver logs del widget dev
logs-widget-dev:
	$(COMPOSE) logs -f widget-dev

# Limpiar todo (contenedores y volúmenes)
clean: down-volumes
	@echo "Contenedores y volúmenes eliminados"

# Ver estado de los contenedores
ps:
	$(COMPOSE) ps

# Reconstruir solo la API
build-api:
	$(COMPOSE) build api

# Recopilar archivos estáticos
collectstatic:
	$(COMPOSE) exec $(API_CONTAINER) python manage.py collectstatic --noinput

