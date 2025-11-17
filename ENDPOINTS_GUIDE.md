# MCP Server API Endpoints Guide

## Overview

The MCP server now provides **TWO distinct endpoints** for different use cases:

1. **`/vector-search`** - Pure vector/semantic search (NO LLM)
2. **`/query`** - RAG (Vector search + LLM generation)

---

## 1. Vector Search Endpoint

### POST `/vector-search`

**Purpose:** Fast semantic search without AI generation

**Use Cases:**
- Quick data retrieval
- Building custom UIs
- Cost-sensitive applications
- Batch processing
- When you need raw similarity scores

**Request:**
```json
{
  "query": "failed payments",
  "customer_id": "CUST-1001",  // optional
  "top_k": 5
}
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
      "name": "David Lee",
      "payment_type": "Virtual Card",
      "payment_amount": 750.0,
      "payment_status": "Failed",
      "_similarity_score": 0.9234,
      "_distance": 0.0766
    }
  ]
}
```

**Pipeline:**
```
Query → Embedding → Vector Search → Results with Scores
```

**Performance:**
- **Latency:** 10-50ms
- **Cost:** $0.00 (no LLM)
- **Output:** Structured JSON

---

## 2. RAG Query Endpoint

### POST `/query`

**Purpose:** AI-powered natural language answers

**Use Cases:**
- Customer-facing Q&A
- Chatbots
- Executive summaries
- Complex multi-document reasoning
- When you need human-readable answers

**Request:**
```json
{
  "query": "Which payments failed and why?",
  "customer_id": "CUST-1001",  // optional
  "top_k": 5
}
```

**Response:**
```json
{
  "answer": "Based on the records, David Lee (CUST-4001) had a failed Virtual Card payment of $750 for office supplies. The failure may be related to his KYC status being Pending, which could have triggered additional verification requirements.",
  "retrieved": [
    {
      "customer_id": "CUST-4001",
      "name": "David Lee",
      "payment_type": "Virtual Card",
      "payment_amount": 750.0,
      "payment_status": "Failed"
    }
  ]
}
```

**Pipeline:**
```
Query → Embedding → Vector Search → Context Assembly → LLM → Answer
```

**Performance:**
- **Latency:** 500-2000ms
- **Cost:** $0.0001-0.01 per query (depends on model)
- **Output:** Natural language

---

## Side-by-Side Comparison

| Feature | `/vector-search` | `/query` (RAG) |
|---------|------------------|----------------|
| **Speed** | ⚡ Very Fast (10-50ms) | 🐢 Slower (500-2000ms) |
| **Cost** | 💰 Free | 💸 LLM costs apply |
| **Output Format** | JSON with scores | Natural language |
| **Similarity Scores** | ✅ Included | ❌ Not included |
| **AI Reasoning** | ❌ No | ✅ Yes |
| **Citations** | ❌ Raw data only | ✅ Source documents |
| **Best For** | Data exploration, APIs | User-facing Q&A, chatbots |

---

## Code Examples

### Python - Vector Search
```python
import requests

response = requests.post(
    "http://localhost:8000/vector-search",
    json={
        "query": "failed transactions",
        "top_k": 5
    }
)

results = response.json()
for doc in results['results']:
    score = doc.get('_similarity_score', 0)
    print(f"[{score:.4f}] {doc['customer_id']}: {doc['payment_status']}")
```

### Python - RAG
```python
import requests

response = requests.post(
    "http://localhost:8000/query",
    json={
        "query": "Which payments failed and why?",
        "top_k": 5
    }
)

result = response.json()
print("Answer:", result['answer'])
print("\nSources:")
for doc in result['retrieved']:
    print(f"- {doc['customer_id']}")
```

### cURL - Vector Search
```bash
curl -X POST http://localhost:8000/vector-search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "failed payments",
    "top_k": 5
  }'
```

### cURL - RAG
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Which payments failed?",
    "top_k": 5
  }'
```

---

## When to Use Which?

### Use `/vector-search` when:
- ✅ Building a custom UI that displays search results
- ✅ Need to show similarity scores to users
- ✅ Processing large batches of queries
- ✅ Cost optimization is priority
- ✅ Latency must be minimal (<100ms)
- ✅ You'll do your own data interpretation

### Use `/query` (RAG) when:
- ✅ Users expect conversational answers
- ✅ Need reasoning across multiple documents
- ✅ Building a customer-facing chatbot
- ✅ Generating reports or summaries
- ✅ Questions require synthesis of information
- ✅ End users aren't technical

---

## Query Examples

### Vector Search Queries
```json
// Find by status
{"query": "unsuccessful transactions", "top_k": 5}

// Find by amount
{"query": "large payments", "top_k": 3}

// Find by type
{"query": "wire transfers", "top_k": 10}

// Security queries
{"query": "authentication failures", "top_k": 5}

// Compliance
{"query": "unverified accounts", "top_k": 10}
```

### RAG Queries
```json
// Analytical questions
{"query": "Why did David Lee's payment fail?"}

// Summary requests
{"query": "Summarize John Mathew's payment history"}

// Compliance questions
{"query": "Are there any compliance issues with current customers?"}

// Trend analysis
{"query": "What patterns do you see in failed payments?"}

// Multi-part questions
{"query": "Which high-value customers have pending KYC?"}
```

---

## Testing

### 1. Run Comparison Script
```bash
# First ingest sample data
python test_rag_query.py

# Then compare both endpoints
python compare_vector_vs_rag.py
```

### 2. Interactive API Docs
- Swagger UI: http://localhost:8000/docs
- Try both endpoints interactively

### 3. Postman
Import `MCP_RAG_Server_v2.postman_collection.json` for organized testing

---

## Architecture Flow

### Vector Search Flow
```
┌─────────────────┐
│  User Query     │
│ "failed payment"│
└────────┬────────┘
         │
         ▼
┌─────────────────────────────┐
│ text2vec-model2vec          │
│ "failed payment" → [vector] │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│ Weaviate Vector Search      │
│ Find nearest neighbors      │
│ by cosine similarity        │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│ Return Results              │
│ - Documents                 │
│ - Similarity scores         │
│ - No LLM generation         │
└─────────────────────────────┘
```

### RAG Flow
```
┌─────────────────┐
│  User Query     │
│ "why failed?"   │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────┐
│ STEP 1: Vector Search       │
│ (same as above)             │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│ STEP 2: Context Assembly    │
│ Format docs as text         │
│ "Customer CUST-4001...      │
│  Payment: Failed..."        │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│ STEP 3: LLM Generation      │
│ OpenRouter API call         │
│ Context + Query → Answer    │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│ Return Answer               │
│ - Natural language text     │
│ - Source documents          │
│ - Citations                 │
└─────────────────────────────┘
```

---

## Error Handling

Both endpoints return similar error responses:

```json
// 500 - Vector search failed
{
  "detail": "Vector search failed: Connection refused"
}

// 500 - LLM generation failed (RAG only)
{
  "detail": "OpenRouter call failed: Unauthorized"
}

// 422 - Validation error
{
  "detail": [
    {
      "loc": ["body", "query"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

---

## Best Practices

### Vector Search
1. Set appropriate `top_k` based on your use case
2. Use `customer_id` filter when possible for faster queries
3. Monitor similarity scores - low scores may indicate poor matches
4. Threshold: Consider scores > 0.7 as good matches

### RAG
1. Start with `top_k=3-5` for most queries
2. Be specific in queries for better answers
3. Expect 500-2000ms latency per query
4. Monitor OpenRouter costs
5. Cache frequent queries if possible

---

## Next Steps

1. **Try the demo:** `python compare_vector_vs_rag.py`
2. **Read API docs:** `API_DOCS.md`
3. **Import Postman:** `MCP_RAG_Server_v2.postman_collection.json`
4. **Explore interactive docs:** http://localhost:8000/docs
