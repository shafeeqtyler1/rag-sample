# MCP RAG Server - Docker Commands
.PHONY: help build up down restart logs ps clean test

# Default target
help:
	@echo "MCP RAG Server - Docker Commands"
	@echo ""
	@echo "Usage: make [target]"
	@echo ""
	@echo "Targets:"
	@echo "  build       Build Docker images"
	@echo "  up          Start all services"
	@echo "  down        Stop all services"
	@echo "  restart     Restart all services"
	@echo "  logs        View logs (follow mode)"
	@echo "  ps          List running containers"
	@echo "  clean       Remove containers and volumes"
	@echo "  test        Test API endpoints"
	@echo "  shell       Open shell in FastAPI container"
	@echo "  rebuild     Rebuild and restart"

# Build images
build:
	docker-compose build

# Start services
up:
	docker-compose up -d
	@echo ""
	@echo "✅ Services started!"
	@echo "FastAPI: http://localhost:8000/docs"
	@echo "Weaviate: http://localhost:8080/v1/meta"

# Stop services
down:
	docker-compose down

# Restart services
restart:
	docker-compose restart

# View logs
logs:
	docker-compose logs -f

# List containers
ps:
	docker-compose ps

# Clean up everything
clean:
	docker-compose down -v
	@echo "✅ All containers and volumes removed"

# Test API
test:
	@echo "Testing FastAPI endpoints..."
	@curl -s http://localhost:8000/docs > /dev/null && echo "✅ FastAPI is running" || echo "❌ FastAPI is not responding"
	@curl -s http://localhost:8080/v1/meta > /dev/null && echo "✅ Weaviate is running" || echo "❌ Weaviate is not responding"

# Open shell in FastAPI container
shell:
	docker exec -it mcp-fastapi /bin/bash

# Rebuild and restart
rebuild:
	docker-compose down
	docker-compose build --no-cache
	docker-compose up -d
	@echo "✅ Rebuild complete!"
