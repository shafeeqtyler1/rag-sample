# Setup Guide

## Quick Start

### 1. Clone/Download the Project

```bash
cd C:\Datas\project\VectorDB
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

```bash
# Copy the example file
copy .env.example .env

# Edit .env and add your OpenRouter API key
# OPENROUTER_API_KEY=your-actual-key-here
```

**Important:** Never commit `.env` to git! It's already in `.gitignore`.

### 5. Start Weaviate

```bash
docker-compose up -d
```

Verify Weaviate is running:
```bash
curl http://localhost:8080/v1/meta
```

### 6. Start the MCP Server

```bash
uvicorn mcp:app --reload --host 0.0.0.0 --port 8000
```

### 7. Verify Setup

Visit http://localhost:8000/docs to see the interactive API documentation.

---

## Environment Variables

### Required

| Variable | Description | Example |
|----------|-------------|---------|
| `OPENROUTER_API_KEY` | Your OpenRouter API key | `sk-or-v1-...` |

### Optional

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENROUTER_MODEL` | `openai/gpt-4o-mini` | Model to use for RAG |
| `WEAVIATE_URL` | `http://localhost:8080` | Weaviate instance URL |
| `WEAVIATE_APIKEY` | `None` | Weaviate API key (if using cloud) |
| `RETRIEVE_K` | `3` | Default number of documents to retrieve |

---

## Getting an OpenRouter API Key

1. Go to https://openrouter.ai/
2. Sign up or log in
3. Navigate to Keys section
4. Create a new API key
5. Copy the key to your `.env` file

---

## Project Structure

```
VectorDB/
├── mcp.py                          # Main FastAPI server
├── docker-compose.yml              # Weaviate setup
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment template
├── .env                            # Your config (not in git)
├── .gitignore                      # Git ignore rules
│
├── main.py                         # Weaviate examples
├── sample.py                       # Schema examples
├── test_rag_query.py              # Full RAG demo
├── demo_vector_search.py          # Vector search demo
├── compare_vector_vs_rag.py       # Comparison script
│
├── API_DOCS.md                    # API documentation
├── ENDPOINTS_GUIDE.md             # Endpoint reference
├── README_DEMO.md                 # Demo instructions
├── SETUP.md                       # This file
│
└── *.postman_collection.json      # Postman collections
```

---

## Running Demos

### 1. Full RAG Demo (Vector + LLM)

```bash
python test_rag_query.py
```

This will:
- Ingest sample customer data
- Run semantic search queries
- Generate AI answers with RAG
- Show examples of both vector search and RAG

### 2. Pure Vector Search Demo

```bash
python demo_vector_search.py
```

Demonstrates:
- Semantic similarity search
- Vector embeddings in action
- How similar concepts cluster

### 3. Side-by-Side Comparison

```bash
python compare_vector_vs_rag.py
```

Compares:
- `/vector-search` (fast, no LLM)
- `/query` (RAG with LLM)
- Performance and cost differences

---

## Testing with Postman

1. Open Postman
2. Import `MCP_RAG_Server_v2.postman_collection.json`
3. Set `baseUrl` variable to `http://localhost:8000`
4. Try the pre-configured requests

---

## API Endpoints

### 1. Ingest Data
```bash
POST /ingest
```

### 2. Vector Search (No LLM)
```bash
POST /vector-search
```
- Fast (10-50ms)
- Free (no LLM costs)
- Returns similarity scores

### 3. RAG Query (Vector + LLM)
```bash
POST /query
```
- Slower (500-2000ms)
- Uses LLM credits
- Returns natural language answers

---

## Troubleshooting

### "Connection refused" to Weaviate

```bash
# Check if Weaviate is running
docker-compose ps

# Restart if needed
docker-compose down
docker-compose up -d

# View logs
docker-compose logs weaviate
```

### "Set OPENROUTER_API_KEY environment variable"

Make sure:
1. `.env` file exists
2. `OPENROUTER_API_KEY` is set in `.env`
3. No quotes around the key value
4. Restart the server after changing `.env`

### "No module named 'weaviate'"

```bash
# Make sure virtual environment is activated
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Reinstall dependencies
pip install -r requirements.txt
```

### Vector search returns no results

```bash
# Ingest sample data first
python test_rag_query.py
```

---

## Security Best Practices

### ✅ DO:
- Use `.env` file for API keys
- Keep `.env` out of version control
- Use different keys for dev/prod
- Rotate API keys regularly
- Review `.gitignore` before committing

### ❌ DON'T:
- Hardcode API keys in source code
- Commit `.env` to git
- Share API keys in chat/email
- Use production keys in development
- Expose API keys in client-side code

---

## Production Deployment

For production, consider:

1. **Environment Variables**: Use platform-specific env var systems
   - Heroku: Config Vars
   - AWS: Systems Manager Parameter Store
   - Azure: App Configuration
   - Docker: Secrets

2. **Weaviate**: Use Weaviate Cloud instead of local instance
   - Set `WEAVIATE_URL` to your cloud instance
   - Add `WEAVIATE_APIKEY` if required

3. **API Security**: Add authentication/authorization
   - API keys
   - OAuth 2.0
   - Rate limiting

4. **Monitoring**: Track usage and costs
   - OpenRouter dashboard
   - Application logs
   - Error tracking (Sentry, etc.)

---

## Resources

- **Weaviate Docs**: https://weaviate.io/developers/weaviate
- **OpenRouter Docs**: https://openrouter.ai/docs
- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **API Reference**: See `API_DOCS.md`
- **Endpoint Guide**: See `ENDPOINTS_GUIDE.md`

---

## Getting Help

If you encounter issues:

1. Check this SETUP.md
2. Review `ENDPOINTS_GUIDE.md` for API usage
3. Check logs: `docker-compose logs`
4. Verify environment variables are set correctly
5. Try the demo scripts to isolate the issue
