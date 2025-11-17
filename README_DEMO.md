# RAG + Vector Search Demonstration

This directory contains demonstration scripts showing how the MCP RAG Server combines **Vector Search** and **RAG (Retrieval-Augmented Generation)**.

## Quick Start

### 1. Start Weaviate
```bash
docker-compose up -d
```

### 2. Start the MCP Server
```bash
# Set your OpenRouter API key
export OPENROUTER_API_KEY="your-key-here"

# Start server
uvicorn mcp:app --reload --host 0.0.0.0 --port 8000
```

### 3. Run Demonstrations

**Option A: Full RAG Demo (Vector + LLM)**
```bash
python test_rag_query.py
```

**Option B: Pure Vector Search Demo**
```bash
python demo_vector_search.py
```

---

## What Each Script Does

### `test_rag_query.py` - Full RAG Pipeline

**Demonstrates:**
- Data ingestion with vectorization
- Semantic search using vector embeddings
- RAG: Vector retrieval + LLM generation
- Natural language answers from retrieved context

**Output:**
- Vector search results (top-k similar documents)
- AI-generated answers based on retrieved context
- Source citations

**Example Queries:**
- "Show me transactions that didn't go through" → Finds failed payments
- "What financial activity happened recently?" → Overview with context
- "Which customers passed identity verification?" → KYC compliance

---

### `demo_vector_search.py` - Pure Vector Search

**Demonstrates:**
- Direct Weaviate vector search (no LLM)
- Semantic similarity scoring
- How embeddings cluster similar concepts
- Vector space visualization

**Shows:**
- How "failed payment" matches "didn't go through"
- Semantic understanding vs keyword matching
- Vector distance/similarity scores
- Combining semantic search + metadata filters

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     USER QUERY                              │
│              "Show me failed payments"                      │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 1: VECTORIZATION (text2vec-model2vec)                │
│  Query → [0.23, -0.45, 0.67, ..., 0.12] (768-dim vector)  │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 2: VECTOR SEARCH (Weaviate)                          │
│  - Find nearest neighbor documents by cosine similarity     │
│  - Return top-k matches (e.g., k=3)                         │
│                                                              │
│  Results:                                                    │
│    [1] payment_status: "Failed" (similarity: 0.92)          │
│    [2] payment_status: "Pending" (similarity: 0.78)         │
│    [3] payment_status: "Completed" (similarity: 0.45)       │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 3: RAG - CONTEXT ASSEMBLY                            │
│  Format retrieved documents into readable context:          │
│                                                              │
│  "customer_id: CUST-4001                                    │
│   payment: Virtual Card $750 Failed                         │
│   KYC: Pending"                                             │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 4: LLM GENERATION (OpenRouter)                       │
│  Prompt:                                                     │
│    Context: [retrieved docs]                                │
│    Question: Show me failed payments                        │
│    Instructions: Answer using ONLY the context             │
│                                                              │
│  Answer:                                                     │
│    "Based on the records, David Lee (CUST-4001) had a      │
│     failed Virtual Card payment of $750 for office         │
│     supplies. His KYC status is Pending."                  │
└─────────────────────────────────────────────────────────────┘
```

---

## Key Concepts

### Vector Embeddings

Text is converted to high-dimensional vectors (e.g., 768 dimensions):
```
"failed payment"        → [0.23, -0.45, 0.67, ..., 0.12]
"unsuccessful transfer" → [0.25, -0.43, 0.65, ..., 0.14]
```

**Similar meanings = Close vectors in space**

### Semantic Search

Finds documents by **meaning**, not keywords:

| Traditional Search | Vector/Semantic Search |
|-------------------|------------------------|
| Query: "failed payment" | Query: "didn't go through" |
| Matches: Exact text "failed payment" | Matches: status="Failed", "Pending", "unsuccessful" |
| Limited to exact words | Understands synonyms, context |

### RAG (Retrieval-Augmented Generation)

Combines best of both worlds:
1. **Retrieval**: Vector search finds relevant documents
2. **Augmentation**: Documents become LLM context
3. **Generation**: LLM generates accurate, grounded answer

**Benefits:**
- ✅ Factual answers (grounded in data, not hallucinated)
- ✅ Source citations (transparency)
- ✅ Natural language (user-friendly)
- ✅ Up-to-date (uses live data, not training data)

---

## Example Outputs

### Vector Search Output (demo_vector_search.py)

```
EXAMPLE 1: Semantic Search - 'transactions that didn't succeed'

Vector Search Results (by semantic similarity):

[1] Match Score: 0.9234
    Customer: CUST-4001 - David Lee
    Payment: Virtual Card - $750
    Status: Failed ← Matched semantically!
    Description: Office supplies purchase
```

### RAG Output (test_rag_query.py)

```
📊 VECTOR SEARCH RESULTS (Semantic Similarity):

[1] Customer: CUST-4001 - David Lee
    Payment: Virtual Card - $750 - Failed
    Description: Office supplies purchase

🤖 RAG ANSWER (LLM Generated from Retrieved Context):

Based on the retrieved records, David Lee (CUST-4001) had a failed
Virtual Card payment of $750.00 for an office supplies purchase.
The payment status is Failed. Note that his KYC status is currently
Pending, which may have contributed to the payment failure.

(Retrieved from customer_id: CUST-4001, payment_description: Office
supplies purchase)
```

---

## Testing Different Query Types

### 1. Payment Status Queries
```python
"Show me failed payments"
"Which transactions are pending?"
"What payments went through successfully?"
```

### 2. Amount-Based Queries
```python
"Show me payments over $5000"
"Large money transfers"
"Small transactions under $1000"
```

### 3. Customer-Specific Queries
```python
"What is John Mathew's payment history?"
"Show activity for CUST-1001"
```

### 4. Compliance Queries
```python
"Which customers have verified KYC?"
"Show me pending verifications"
"Who passed identity checks?"
```

### 5. Security Queries
```python
"Show failed login attempts"
"Authentication problems"
"Suspicious login activity"
```

---

## Understanding the Results

### Vector Search Metrics

- **Similarity Score**: 0.0 to 1.0 (higher = more similar)
- **Distance**: Lower distance = higher similarity
- **Ranking**: Results ordered by semantic relevance

### RAG Quality Indicators

✅ **Good RAG Answer:**
- Directly addresses the question
- Cites specific retrieved records
- Admits "I don't know" if context insufficient
- Provides relevant details from context

❌ **Poor RAG Answer:**
- Generic or vague response
- No source citations
- Information not in retrieved context (hallucination)

---

## Troubleshooting

### "Connection refused" error
```bash
# Start Weaviate
docker-compose up -d

# Verify it's running
curl http://localhost:8080/v1/meta
```

### "No results found"
```bash
# Ingest sample data first
python test_rag_query.py
```

### "OpenRouter authentication failed"
```bash
# Set valid API key
export OPENROUTER_API_KEY="sk-or-..."

# Verify it's set
echo $OPENROUTER_API_KEY
```

### Empty vector search results
- Make sure data is ingested
- Check if Weaviate vectorizer is running
- Verify collection exists

---

## Next Steps

1. **Explore the API**: Open http://localhost:8000/docs
2. **Test with Postman**: Import `MCP_RAG_Server.postman_collection.json`
3. **Read API Docs**: See `API_DOCS.md`
4. **Customize queries**: Modify the demo scripts
5. **Integrate**: Use the API in your applications

---

## Performance Notes

### Vector Search
- **Speed**: ~10-50ms for local Weaviate
- **Accuracy**: Depends on embedding model quality
- **Scalability**: Millions of vectors with HNSW index

### RAG Pipeline
- **Total latency**: 500-2000ms
  - Vector search: 10-50ms
  - LLM generation: 500-2000ms (varies by model)
- **Cost**: Depends on OpenRouter model chosen
  - gpt-4o-mini: ~$0.0001 per query
  - claude-3-opus: ~$0.01 per query

---

## Additional Resources

- **Weaviate Docs**: https://weaviate.io/developers/weaviate
- **OpenRouter Docs**: https://openrouter.ai/docs
- **RAG Concepts**: https://www.anthropic.com/research/retrieval-augmented-generation
- **Vector Embeddings**: https://platform.openai.com/docs/guides/embeddings
