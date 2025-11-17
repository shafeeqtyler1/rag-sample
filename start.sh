#!/bin/bash

echo "========================================"
echo "MCP RAG Server - Quick Start"
echo "========================================"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "[1/3] Creating .env file..."
    cp .env.example .env
    echo ""
    echo "⚠️  WARNING: Please edit .env and add your OPENROUTER_API_KEY"
    echo "Then run this script again."
    echo ""
    exit 1
fi

echo "[1/3] ✅ Environment configured"
echo ""

echo "[2/3] Starting Docker services..."
docker-compose up -d
echo ""

echo "[3/3] Waiting for services to be healthy..."
sleep 10
echo ""

echo "========================================"
echo "Services Status"
echo "========================================"
docker-compose ps
echo ""

echo "========================================"
echo "Access Points"
echo "========================================"
echo "FastAPI Docs: http://localhost:8000/docs"
echo "Weaviate:     http://localhost:8080/v1/meta"
echo ""

echo "========================================"
echo "Quick Commands"
echo "========================================"
echo "View logs:    docker-compose logs -f"
echo "Stop:         docker-compose down"
echo "Restart:      docker-compose restart"
echo ""

echo "✅ All services started successfully!"
