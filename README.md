# MCP RAG Server

**Retrieval-Augmented Generation (RAG) API with Vector Search powered by Weaviate and OpenRouter**

A production-ready FastAPI server that combines semantic vector search with LLM-powered question answering for fintech customer data. Fully containerized with Docker for easy deployment.

---

## 🚀 Quick Start (Docker)

### Prerequisites
- Docker Desktop
- OpenRouter API Key ([Get one](https://openrouter.ai/))

### 1-2-3 Start

```bash
# 1. Configure
copy .env.example .env
# Edit .env and add your OPENROUTER_API_KEY

# 2. Start
docker-compose up -d

# 3. Use
open http://localhost:8000/docs
```

That's it! All services are running.

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────┐
│                  CLIENT REQUEST                       │
└────────────────────┬─────────────────────────────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   FastAPI Server      │  Port 8000
         │   (mcp-fastapi)       │
         └───────────┬───────────┘
                     │
        ┌────────────┴────────────┐
        │                         │
        ▼                         ▼
┌──────────────┐         ┌──────────────┐
│ Vector Search│         │  RAG Query   │
│ /vector-     │         │  /query      │
│  search      │         │              │
└──────┬───────┘         └──────┬───────┘
       │                        │
       │    ┌───────────────────┘
       │    │
       ▼    ▼
┌──────────────────────┐
│   Weaviate Vector DB │  Port 8080
│   (mcp-weaviate)     │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  text2vec-model2vec  │  Internal
│  (mcp-embeddings)    │
└──────────────────────┘
           │
           ▼
      [Embeddings]
           │
           └──► OpenRouter LLM (RAG only)
```

---

## 📦 What's Inside

### Services

| Service | Purpose | Port |
|---------|---------|------|
| **mcp-fastapi** | REST API (FastAPI) | 8000 |
| **mcp-weaviate** | Vector Database | 8080 |
| **mcp-embeddings** | Text embedding model | Internal |

### Key Features

✅ **Two Query Modes:**
- `/vector-search` - Pure semantic search (fast, free)
- `/query` - RAG with LLM answers (intelligent, cited)

✅ **Semantic Search:** Understands meaning, not just keywords

✅ **Automatic Embeddings:** text2vec-model2vec generates vectors

✅ **Production Ready:** Health checks, auto-restart, logging

✅ **Hot Reload:** Code changes reload automatically

---

## 🎯 Use Cases

- **Customer Support:** Q&A over customer records
- **Compliance:** KYC/KYB status queries
- **Fraud Detection:** Failed payment analysis
- **Data Exploration:** Semantic search over transactions

---

## 📖 Documentation

| Document | Description |
|----------|-------------|
| [DOCKER_README.md](DOCKER_README.md) | **Complete Docker guide** |
| [ENDPOINTS_GUIDE.md](ENDPOINTS_GUIDE.md) | API endpoint reference |
| [API_DOCS.md](API_DOCS.md) | Full API documentation |
| [SETUP.md](SETUP.md) | Local development setup |
| [README_DEMO.md](README_DEMO.md) | Demo scripts guide |

---

## 🔧 API Endpoints

### 1. Vector Search (No LLM)

```bash
POST /vector-search
```

**Fast semantic search** - Returns raw results with similarity scores

```bash
curl -X POST http://localhost:8000/vector-search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "failed payments",
    "top_k": 5
  }'
```

**Response:**
```json
{
  "query": "failed payments",
  "search_type": "vector_semantic",
  "count": 2,
  "results": [
    {
      "customer_id": "CUST-4001",
      "payment_status": "Failed",
      "_similarity_score": 0.9234,
      "_distance": 0.0766
    }
  ]
}
```

### 2. RAG Query (Vector + LLM)

```bash
POST /query
```

**Intelligent answers** - Natural language responses with citations

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Which payments failed and why?",
    "top_k": 5
  }'
```

**Response:**
```json
{
  "answer": "Based on the records, David Lee (CUST-4001) had a failed Virtual Card payment of $750 for office supplies...",
  "retrieved": [...]
}
```

### 3. Ingest Data

```bash
POST /ingest
```

```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '[
    {
      "customer_id": "CUST-1001",
      "name": "John Doe",
      "payment_type": "ACH",
      "payment_amount": 250.00,
      "payment_status": "Completed"
    }
  ]'
```

---

## 🐳 Docker Commands

### Using Make (Recommended)

```bash
make up        # Start all services
make logs      # View logs
make ps        # List containers
make down      # Stop services
make clean     # Remove everything
make test      # Test endpoints
```

### Using Docker Compose

```bash
# Start
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down

# Rebuild
docker-compose up -d --build
```

---

## 📊 Comparison: Vector Search vs RAG

| Feature | `/vector-search` | `/query` (RAG) |
|---------|------------------|----------------|
| **Speed** | ⚡ 10-50ms | 🐢 500-2000ms |
| **Cost** | 💰 Free | 💸 LLM costs |
| **Output** | JSON + scores | Natural language |
| **Use Case** | Data exploration | User-facing Q&A |

**When to use what:**
- **Vector Search**: Building UIs, batch processing, cost-sensitive
- **RAG**: Chatbots, customer support, executive summaries

---

## 🧪 Testing

### Interactive API Docs

Visit http://localhost:8000/docs for Swagger UI

### Demo Scripts

```bash
# Install dependencies (if running outside Docker)
pip install -r requirements.txt

# Run demos
python test_rag_query.py           # Full RAG demo
python demo_vector_search.py       # Vector search only
python compare_vector_vs_rag.py    # Side-by-side comparison
```

### Postman

Import `MCP_RAG_Server_v2.postman_collection.json`

---

## 🔐 Security

### Environment Variables

**Never commit `.env` to git!** It contains your API key.

```bash
# ✅ Good - Use .env file
OPENROUTER_API_KEY=sk-or-v1-xxx

# ❌ Bad - Hardcoded in source
api_key = "sk-or-v1-xxx"
```

### Docker Security

- ✅ Non-root user in container
- ✅ Health checks enabled
- ✅ Isolated network
- ✅ Read-only mounts (optional)

---

## 🌍 Deployment

### Local Development

```bash
docker-compose up -d
```

### Cloud Deployment

**Docker Hub:**
```bash
docker build -t username/mcp-server .
docker push username/mcp-server
```

**Cloud Run / Fargate / Azure Container Instances:**
- Use `docker-compose.yml` as template
- Set environment variables in platform
- Use managed Weaviate Cloud

---

## 🛠️ Troubleshooting

### Services not starting?

```bash
# Check logs
docker-compose logs

# Restart
docker-compose restart

# Clean rebuild
docker-compose down -v
docker-compose up -d --build
```

### API key errors?

```bash
# Verify .env file exists
cat .env

# Check it's loaded
docker-compose config | grep OPENROUTER
```

### Can't connect to Weaviate?

Inside Docker, use service name:
```bash
WEAVIATE_URL=http://weaviate:8080
```

Outside Docker, use localhost:
```bash
WEAVIATE_URL=http://localhost:8080
```

---

## 📚 Learn More

### Technologies Used

- **[FastAPI](https://fastapi.tiangolo.com/)** - Modern Python web framework
- **[Weaviate](https://weaviate.io/)** - Vector database
- **[OpenRouter](https://openrouter.ai/)** - LLM API gateway
- **[Docker](https://www.docker.com/)** - Containerization
- **[text2vec-model2vec](https://github.com/weaviate/model2vec)** - Embedding model

### RAG Concepts

- [What is RAG?](https://www.anthropic.com/research/retrieval-augmented-generation)
- [Vector Embeddings](https://platform.openai.com/docs/guides/embeddings)
- [Semantic Search](https://weaviate.io/developers/weaviate/concepts/vector-search)

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test with `docker-compose up -d`
5. Submit a pull request

---

## 📄 License

MIT License - See LICENSE file

---

## 🆘 Support

- **Documentation**: See `/docs` folder
- **Issues**: GitHub Issues
- **API Docs**: http://localhost:8000/docs

---

## ⚡ Quick Reference

```bash
# Start everything
docker-compose up -d

# View API docs
open http://localhost:8000/docs

# Test vector search
curl -X POST http://localhost:8000/vector-search \
  -H "Content-Type: application/json" \
  -d '{"query": "test", "top_k": 3}'

# Test RAG
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "test question", "top_k": 3}'

# View logs
docker-compose logs -f

# Stop everything
docker-compose down
```

---

**Built with ❤️ using FastAPI, Weaviate, and OpenRouter**
