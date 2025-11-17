# 🐳 Docker Quick Start

## 5-Minute Setup

### Prerequisites

- ✅ Docker Desktop installed
- ✅ OpenRouter API key

### Step 1: Clone & Configure

```bash
# Navigate to project
cd VectorDB

# Copy environment template
copy .env.example .env    # Windows
cp .env.example .env      # Linux/Mac

# Edit .env and add your API key
# OPENROUTER_API_KEY=sk-or-v1-your-key-here
```

### Step 2: Start Services

**Windows:**
```bash
start.bat
```

**Linux/Mac:**
```bash
chmod +x start.sh
./start.sh
```

**Or manually:**
```bash
docker-compose up -d
```

### Step 3: Verify

Visit http://localhost:8000/docs

---

## What Just Happened?

Docker started 3 containers:

1. **mcp-fastapi** (Port 8000) - REST API
2. **mcp-weaviate** (Port 8080) - Vector database
3. **mcp-embeddings** (Internal) - Text embedding model

All running in isolated network with health checks.

---

## Test the API

### 1. Vector Search (Fast, No LLM)

```bash
curl -X POST http://localhost:8000/vector-search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "failed payments",
    "top_k": 5
  }'
```

**Response:** JSON with similarity scores

### 2. RAG Query (Vector + AI Answer)

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Which payments failed?",
    "top_k": 5
  }'
```

**Response:** Natural language answer with citations

---

## Common Commands

```bash
# View logs
docker-compose logs -f

# Check status
docker-compose ps

# Restart
docker-compose restart

# Stop
docker-compose down

# Rebuild
docker-compose up -d --build
```

---

## Architecture

```
┌─────────────────┐
│   Your Browser  │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────┐
│  FastAPI (localhost:8000)       │
│  • /vector-search (fast)        │
│  • /query (RAG)                 │
│  • /ingest (add data)           │
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│  Weaviate (localhost:8080)      │
│  • Vector storage               │
│  • Semantic search              │
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│  text2vec-model2vec (internal)  │
│  • Generate embeddings          │
└─────────────────────────────────┘
```

---

## Troubleshooting

### Services not healthy?

```bash
# Check logs
docker-compose logs

# Wait longer (services need ~30s to start)
sleep 30
docker-compose ps
```

### Port already in use?

```bash
# Find what's using port 8000
netstat -ano | findstr :8000  # Windows
lsof -i :8000                  # Linux/Mac

# Stop conflicting service or change port in docker-compose.yml
```

### Environment variable not set?

```bash
# Verify .env exists
cat .env

# Check it has OPENROUTER_API_KEY
cat .env | grep OPENROUTER_API_KEY

# Restart after editing .env
docker-compose restart
```

---

## Next Steps

1. ✅ **Read API Docs**: http://localhost:8000/docs
2. ✅ **Import Postman**: `MCP_RAG_Server_v2.postman_collection.json`
3. ✅ **Run Demos**: `python test_rag_query.py`
4. ✅ **Read Full Guide**: [DOCKER_README.md](DOCKER_README.md)

---

## Environment Variables

Required in `.env`:

```bash
# REQUIRED
OPENROUTER_API_KEY=sk-or-v1-your-key-here

# OPTIONAL (has defaults)
OPENROUTER_MODEL=openai/gpt-4o-mini
WEAVIATE_URL=http://weaviate:8080
RETRIEVE_K=3
```

---

## Production Deployment

For production:

1. **Remove hot reload**:
   ```dockerfile
   CMD ["uvicorn", "mcp:app", "--host", "0.0.0.0", "--port", "8000"]
   ```

2. **Add workers**:
   ```dockerfile
   CMD ["uvicorn", "mcp:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
   ```

3. **Use secrets** instead of .env
4. **Add HTTPS** with reverse proxy
5. **Enable authentication**
6. **Use managed Weaviate Cloud**

---

## Summary

✅ **One command start**: `docker-compose up -d`

✅ **Three services**: FastAPI + Weaviate + Embeddings

✅ **Two modes**: Vector search (fast) + RAG (smart)

✅ **Zero dependencies**: Everything in Docker

✅ **Hot reload**: Code changes apply automatically

---

**Happy coding! 🚀**
