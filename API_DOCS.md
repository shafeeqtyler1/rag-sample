# MCP RAG Server API Documentation

## Overview

The MCP RAG Server is a FastAPI-based service that provides semantic search and Retrieval-Augmented Generation (RAG) capabilities for fintech customer data. It combines Weaviate vector database for semantic retrieval with OpenRouter for AI-powered responses.

**Base URL:** `http://localhost:8000`

## Architecture

- **Vector Database:** Weaviate (local instance on port 8080)
- **LLM Provider:** OpenRouter (supports multiple models)
- **Embedding Model:** text2vec-model2vec
- **Framework:** FastAPI + Uvicorn

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENROUTER_API_KEY` | Yes | - | Your OpenRouter API key |
| `OPENROUTER_MODEL` | No | `openai/gpt-4o-mini` | Model to use for completions |
| `WEAVIATE_URL` | No | `http://localhost:8080` | Weaviate instance URL |
| `WEAVIATE_APIKEY` | No | `None` | Weaviate API key (if using cloud) |
| `RETRIEVE_K` | No | `3` | Default number of documents to retrieve |

## Setup

```bash
# Set environment variable
export OPENROUTER_API_KEY="your-api-key-here"

# Start Weaviate
docker-compose up -d

# Install dependencies
pip install -r requirements.txt

# Run server
uvicorn mcp:app --reload --host 0.0.0.0 --port 8000
```

## Data Models

### IngestDoc

Document model for ingesting customer data.

```json
{
  "customer_id": "string",
  "business_id": "string",
  "name": "string",
  "content": {},
  "payment_type": "string",
  "payment_amount": 0.0,
  "payment_description": "string",
  "payment_status": "string",
  "metadata": {}
}
```

**Fields:**
- `customer_id` (string, optional): Customer identifier
- `business_id` (string, optional): Business identifier
- `name` (string, optional): Customer/business name
- `content` (object, optional): Arbitrary structured data
- `payment_type` (string, optional): Type of payment (ACH, Wire, Virtual Card, etc.)
- `payment_amount` (float, optional): Payment amount
- `payment_description` (string, optional): Payment description
- `payment_status` (string, optional): Payment status (Pending, Completed, Failed)
- `metadata` (object, optional): Additional metadata (KYC status, login info, etc.)

### QueryRequest

Request model for RAG queries.

```json
{
  "query": "string",
  "customer_id": "string",
  "top_k": 3
}
```

**Fields:**
- `query` (string, required): Natural language question
- `customer_id` (string, optional): Filter results by customer ID
- `top_k` (integer, optional): Number of documents to retrieve (default: 3)

### QueryResponse

Response model for RAG queries.

```json
{
  "answer": "string",
  "retrieved": [
    {
      "customer_id": "string",
      "name": "string",
      "payment_type": "string",
      "payment_amount": 0.0,
      "payment_description": "string",
      "payment_status": "string",
      "kyc_status": "string",
      "kyc_date": "string",
      "login_ip": "string",
      "login_device": "string",
      "login_status": "string"
    }
  ]
}
```

**Fields:**
- `answer` (string): AI-generated answer based on retrieved context
- `retrieved` (array): List of documents retrieved from vector database

## Endpoints

### POST /ingest

Bulk insert customer documents into the vector database.

**Request:**
```http
POST /ingest
Content-Type: application/json

[
  {
    "customer_id": "CUST-1001",
    "name": "John Doe",
    "payment_type": "ACH",
    "payment_amount": 250.00,
    "payment_description": "Utility bill payment",
    "payment_status": "Completed",
    "metadata": {
      "kyc_status": "Verified",
      "kyc_date": "2025-01-15",
      "login_ip": "192.168.1.100",
      "login_device": "Chrome - Windows",
      "login_status": "Success"
    }
  },
  {
    "customer_id": "CUST-2001",
    "business_id": "BUS-5001",
    "name": "Acme Corp",
    "payment_type": "Virtual Card",
    "payment_amount": 5000.00,
    "payment_description": "AWS Services",
    "payment_status": "Completed"
  }
]
```

**Response:**
```http
HTTP/1.1 201 Created
Content-Type: application/json

{
  "inserted": 2
}
```

**cURL Example:**
```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '[
    {
      "customer_id": "CUST-1001",
      "name": "John Doe",
      "payment_type": "ACH",
      "payment_amount": 250.00,
      "payment_description": "Utility bill payment",
      "payment_status": "Completed"
    }
  ]'
```

### POST /query

Perform a RAG query - retrieves relevant documents and generates an AI answer.

**Request:**
```http
POST /query
Content-Type: application/json

{
  "query": "What payments did John Doe make?",
  "customer_id": "CUST-1001",
  "top_k": 5
}
```

**Response:**
```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "answer": "John Doe made an ACH payment of $250.00 for a utility bill payment. The payment status is Completed. (Retrieved from customer_id: CUST-1001, payment_description: Utility bill payment)",
  "retrieved": [
    {
      "customer_id": "CUST-1001",
      "name": "John Doe",
      "content_text": "",
      "payment_type": "ACH",
      "payment_amount": 250.0,
      "payment_description": "Utility bill payment",
      "payment_status": "Completed",
      "kyc_status": "Verified",
      "kyc_date": "2025-01-15",
      "login_ip": "192.168.1.100",
      "login_device": "Chrome - Windows",
      "login_status": "Success"
    }
  ]
}
```

**cURL Example:**
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What payments did John Doe make?",
    "customer_id": "CUST-1001",
    "top_k": 5
  }'
```

**Query without customer filter:**
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Show me all virtual card payments"
  }'
```

## Database Schema

### CustomerData Collection

The Weaviate collection stores customer data with the following properties:

| Property | Type | Description |
|----------|------|-------------|
| `customer_id` | TEXT | Customer identifier |
| `business_id` | TEXT | Business identifier |
| `name` | TEXT | Customer/business name |
| `content_text` | TEXT | Textual summary for semantic search |
| `kyc_status` | TEXT | KYC/KYB verification status |
| `kyc_date` | TEXT | KYC verification date |
| `login_ip` | TEXT | Last login IP address |
| `login_device` | TEXT | Last login device info |
| `login_status` | TEXT | Last login status |
| `payment_type` | TEXT | Payment type |
| `payment_amount` | NUMBER | Payment amount |
| `payment_description` | TEXT | Payment description |
| `payment_status` | TEXT | Payment status |

**Vector Configuration:** Uses `text2vec-model2vec` for automatic text vectorization.

## Error Responses

### 500 Internal Server Error - Weaviate Query Failed

```json
{
  "detail": "Weaviate query failed: Connection refused"
}
```

### 500 Internal Server Error - OpenRouter Call Failed

```json
{
  "detail": "OpenRouter call failed: Unauthorized"
}
```

### 422 Unprocessable Entity - Validation Error

```json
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

## How It Works

### RAG Pipeline

1. **Document Ingestion:**
   - Documents are inserted into Weaviate
   - Text fields are automatically vectorized using text2vec-model2vec
   - Structured properties are stored for filtering

2. **Query Processing:**
   - User submits natural language query
   - Query is vectorized and semantic search is performed
   - Optional filtering by customer_id
   - Top-k most relevant documents are retrieved

3. **Answer Generation:**
   - Retrieved documents are formatted into context
   - Context + query sent to OpenRouter LLM
   - LLM generates grounded answer citing sources
   - Response includes both answer and retrieved documents

### Semantic Search

The vector database enables semantic search, meaning queries match by meaning rather than exact keywords:

- Query: "failed login attempts" → Matches documents with login_status: "Failed"
- Query: "pending transactions" → Matches documents with payment_status: "Pending"
- Query: "verified customers" → Matches documents with kyc_status: "Verified"

## Example Use Cases

### 1. Customer Payment History

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is the payment history for CUST-1001?",
    "customer_id": "CUST-1001"
  }'
```

### 2. KYC Status Check

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Show me customers with verified KYC status"
  }'
```

### 3. Failed Login Investigation

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Show me recent failed login attempts",
    "top_k": 10
  }'
```

### 4. High-Value Transactions

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Show me payments over $5000"
  }'
```

## OpenRouter Models

You can use any model available on OpenRouter by setting the `OPENROUTER_MODEL` environment variable:

- `openai/gpt-4o-mini` (default, fast and cheap)
- `openai/gpt-4o`
- `anthropic/claude-3-sonnet`
- `anthropic/claude-3-opus`
- `google/gemini-pro`
- `meta-llama/llama-3-70b-instruct`

See [OpenRouter documentation](https://openrouter.ai/docs) for full list.

## Interactive API Documentation

FastAPI provides automatic interactive API documentation:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## Rate Limits & Costs

- **Weaviate:** No rate limits (local instance)
- **OpenRouter:** Depends on your API key tier and chosen model
  - Check your usage at https://openrouter.ai/activity

## Security Considerations

1. Never commit API keys to version control
2. Use environment variables for sensitive configuration
3. Implement authentication/authorization for production use
4. Validate and sanitize user inputs
5. Use HTTPS in production
6. Implement rate limiting for public-facing APIs

## Troubleshooting

### Weaviate Connection Errors

Ensure Weaviate is running:
```bash
docker-compose ps
curl http://localhost:8080/v1/meta
```

### OpenRouter Authentication Errors

Verify your API key:
```bash
export OPENROUTER_API_KEY="your-key-here"
```

### Empty Results

Check if data is ingested:
```bash
# Ingest sample data first
curl -X POST http://localhost:8000/ingest -H "Content-Type: application/json" -d '[...]'
```
