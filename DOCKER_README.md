# Docker Setup Guide

## 🐳 Complete Dockerized MCP RAG Server

This setup runs the entire stack in Docker containers:
- **FastAPI MCP Server** (Port 8000)
- **Weaviate Vector Database** (Port 8080)
- **text2vec-model2vec** (Embedding model)

All services run in an isolated Docker network with automatic health checks and restart policies.

---

## Quick Start

### Prerequisites
- Docker Desktop installed ([Download](https://www.docker.com/products/docker-desktop))
- Docker Compose v2+ (included with Docker Desktop)

### 1. Configure Environment

```bash
# Copy environment template
copy .env.example .env

# Edit .env and add your OpenRouter API key
# OPENROUTER_API_KEY=sk-or-v1-your-key-here
```

### 2. Start All Services

```bash
# Build and start all containers
docker-compose up -d

# View logs
docker-compose logs -f
```

### 3. Verify Services

```bash
# Check all containers are running
docker-compose ps

# Should show:
# - mcp-weaviate (healthy)
# - mcp-embeddings (healthy)
# - mcp-fastapi (healthy)
```

### 4. Access Services

- **FastAPI Docs**: http://localhost:8000/docs
- **Weaviate Console**: http://localhost:8080/v1/meta
- **API Endpoint**: http://localhost:8000

---

## Docker Compose Services

### Architecture

```
┌─────────────────────────────────────────────────┐
│              Docker Network (mcp-network)        │
│                                                  │
│  ┌──────────────────┐                           │
│  │  mcp-fastapi     │  Port 8000                │
│  │  (FastAPI App)   │◄─────────────── External  │
│  └────────┬─────────┘                           │
│           │                                      │
│           │ http://weaviate:8080                 │
│           ▼                                      │
│  ┌──────────────────┐                           │
│  │  mcp-weaviate    │  Port 8080                │
│  │  (Vector DB)     │◄─────────────── External  │
│  └────────┬─────────┘                           │
│           │                                      │
│           │ http://text2vec-model2vec:8080       │
│           ▼                                      │
│  ┌──────────────────┐                           │
│  │  mcp-embeddings  │  Internal only            │
│  │  (Text2Vec)      │                           │
│  └──────────────────┘                           │
│                                                  │
└─────────────────────────────────────────────────┘
```

### Service Details

#### 1. `mcp-fastapi` (FastAPI Server)
- **Image**: Built from `Dockerfile`
- **Port**: 8000 (mapped to host)
- **Purpose**: REST API for vector search and RAG queries
- **Environment**: Reads from `.env` file
- **Health Check**: `curl http://localhost:8000/docs`
- **Depends On**: Weaviate + Embeddings (waits for healthy status)

#### 2. `weaviate` (Vector Database)
- **Image**: `cr.weaviate.io/semitechnologies/weaviate:1.32.2`
- **Ports**: 8080, 50051
- **Purpose**: Vector storage and semantic search
- **Volume**: `mcp-weaviate-data` (persistent storage)
- **Health Check**: `wget http://localhost:8080/v1/.well-known/ready`

#### 3. `text2vec-model2vec` (Embedding Model)
- **Image**: `cr.weaviate.io/semitechnologies/model2vec-inference:minishlab-potion-base-32M`
- **Purpose**: Generate vector embeddings from text
- **Internal Only**: Not exposed to host
- **Health Check**: `wget http://localhost:8080/.well-known/live`

---

## Docker Commands

### Start Services

```bash
# Start all services in background
docker-compose up -d

# Start and view logs
docker-compose up

# Start specific service
docker-compose up -d mcp-server
```

### Stop Services

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (⚠️ deletes data)
docker-compose down -v
```

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f mcp-server
docker-compose logs -f weaviate

# Last 100 lines
docker-compose logs --tail=100
```

### Rebuild

```bash
# Rebuild FastAPI container after code changes
docker-compose build mcp-server

# Rebuild and restart
docker-compose up -d --build mcp-server

# Force complete rebuild
docker-compose build --no-cache
```

### Service Management

```bash
# Restart a service
docker-compose restart mcp-server

# View running containers
docker-compose ps

# View resource usage
docker stats mcp-fastapi mcp-weaviate
```

---

## Development Workflow

### Hot Reload Enabled

The FastAPI container has volume mounts for hot reload:
```yaml
volumes:
  - ./mcp.py:/app/mcp.py
```

**Changes to these files reload automatically:**
- `mcp.py`
- `main.py`
- `sample.py`

### Testing API

```bash
# Vector search
curl -X POST http://localhost:8000/vector-search \
  -H "Content-Type: application/json" \
  -d '{"query": "failed payments", "top_k": 5}'

# RAG query
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Which payments failed?", "top_k": 5}'

# Ingest data
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '[{"customer_id":"CUST-1001","name":"Test","payment_type":"ACH","payment_amount":100}]'
```

---

## Environment Variables

Environment variables are passed from `.env` to containers via `docker-compose.yml`.

### FastAPI Container Variables

```yaml
environment:
  WEAVIATE_URL: http://weaviate:8080  # Use service name, not localhost
  OPENROUTER_API_KEY: ${OPENROUTER_API_KEY}
  OPENROUTER_MODEL: ${OPENROUTER_MODEL:-openai/gpt-4o-mini}
  RETRIEVE_K: ${RETRIEVE_K:-3}
```

**Important**: Inside containers, use service names (`http://weaviate:8080`) not `localhost`.

---

## Networking

### Internal Communication

Services communicate via Docker network `mcp-network`:
- FastAPI → Weaviate: `http://weaviate:8080`
- Weaviate → Embeddings: `http://text2vec-model2vec:8080`

### External Access

From your host machine:
- FastAPI: `http://localhost:8000`
- Weaviate: `http://localhost:8080`

---

## Data Persistence

### Weaviate Data Volume

```yaml
volumes:
  weaviate_data:
    name: mcp-weaviate-data
```

**Location**: Docker manages volume location
**Persistence**: Data survives container restarts
**Delete**: `docker-compose down -v` removes volume

### Inspect Volume

```bash
# List volumes
docker volume ls

# Inspect volume
docker volume inspect mcp-weaviate-data

# Backup volume
docker run --rm -v mcp-weaviate-data:/data -v $(pwd):/backup \
  alpine tar czf /backup/weaviate-backup.tar.gz -C /data .

# Restore volume
docker run --rm -v mcp-weaviate-data:/data -v $(pwd):/backup \
  alpine tar xzf /backup/weaviate-backup.tar.gz -C /data
```

---

## Health Checks

All services have health checks for reliability:

```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:8000/docs"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 40s
```

### Check Health Status

```bash
# View health status
docker-compose ps

# Detailed health info
docker inspect mcp-fastapi --format='{{.State.Health.Status}}'
```

---

## Troubleshooting

### Services Won't Start

```bash
# Check logs for errors
docker-compose logs

# Check if ports are already in use
netstat -ano | findstr :8000
netstat -ano | findstr :8080

# Remove old containers and volumes
docker-compose down -v
docker-compose up -d
```

### "Connection refused" Errors

```bash
# Wait for services to be healthy
docker-compose ps

# Check health checks are passing
docker-compose logs weaviate | grep -i health
docker-compose logs mcp-server | grep -i health
```

### FastAPI Can't Connect to Weaviate

**Problem**: Using `http://localhost:8080` inside container

**Solution**: Update `WEAVIATE_URL` in `.env`:
```bash
# For Docker (inside containers)
WEAVIATE_URL=http://weaviate:8080

# For local development (outside Docker)
WEAVIATE_URL=http://localhost:8080
```

### Container Keeps Restarting

```bash
# View crash logs
docker-compose logs --tail=50 mcp-server

# Check if environment variables are set
docker-compose config

# Ensure OPENROUTER_API_KEY is in .env
cat .env | grep OPENROUTER_API_KEY
```

### Out of Memory

```bash
# Check resource usage
docker stats

# Increase Docker memory limit:
# Docker Desktop → Settings → Resources → Memory
```

---

## Production Deployment

### Docker Compose Production

```bash
# Create production override
cat > docker-compose.prod.yml << 'EOF'
version: '3.8'
services:
  mcp-server:
    restart: always
    environment:
      - PYTHONUNBUFFERED=1
    command: ["uvicorn", "mcp:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
    volumes: []  # Remove volume mounts for production
EOF

# Run with production config
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

### Security Hardening

1. **Remove --reload** in production:
   ```dockerfile
   CMD ["uvicorn", "mcp:app", "--host", "0.0.0.0", "--port", "8000"]
   ```

2. **Use secrets** instead of environment variables:
   ```yaml
   services:
     mcp-server:
       secrets:
         - openrouter_key
   secrets:
     openrouter_key:
       file: ./secrets/openrouter_key.txt
   ```

3. **Add authentication** to FastAPI
4. **Use HTTPS** with reverse proxy (nginx)
5. **Enable firewall** rules
6. **Regular security updates**

---

## Scaling

### Multiple Workers

Edit `Dockerfile` CMD:
```dockerfile
CMD ["uvicorn", "mcp:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

### Multiple Replicas

```bash
# Scale FastAPI service
docker-compose up -d --scale mcp-server=3

# Add load balancer (nginx) in front
```

---

## Monitoring

### Container Metrics

```bash
# Real-time stats
docker stats mcp-fastapi mcp-weaviate

# Export metrics
docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}"
```

### Logs to File

```bash
# Export logs
docker-compose logs > logs.txt

# Follow logs with timestamp
docker-compose logs -f --timestamps
```

---

## Cleanup

### Remove Everything

```bash
# Stop and remove containers, networks
docker-compose down

# Also remove volumes (⚠️ deletes all data)
docker-compose down -v

# Remove images
docker rmi $(docker images -q 'mcp-*')

# Complete cleanup
docker system prune -a --volumes
```

---

## Summary

✅ **Advantages of Docker Setup:**
- All dependencies bundled
- Consistent environment
- Easy to share and deploy
- Isolated networking
- Automatic restarts
- Health monitoring
- One-command startup

📦 **Services Running:**
- FastAPI (http://localhost:8000)
- Weaviate (http://localhost:8080)
- Embeddings (internal)

🚀 **Quick Commands:**
```bash
docker-compose up -d      # Start
docker-compose logs -f    # View logs
docker-compose down       # Stop
docker-compose ps         # Status
```
