# mcp_server.py
import os
import typing as t
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
import weaviate
from weaviate.classes.config import Configure, DataType, Property
from weaviate.classes.query import Filter
import httpx
import asyncio

# ----- Config via ENV -----
WEAVIATE_URL = os.getenv("WEAVIATE_URL", "http://localhost:8080")
WEAVIATE_APIKEY = os.getenv("WEAVIATE_APIKEY", None)  # if you use an API key with Weaviate
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", None)
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")  # change as you prefer
RETRIEVE_K = int(os.getenv("RETRIEVE_K", "3"))

if OPENROUTER_API_KEY is None:
    raise RuntimeError("Set OPENROUTER_API_KEY environment variable before running the server.")

# ----- Pydantic models -----
class IngestDoc(BaseModel):
    customer_id: str = None
    business_id: str = None
    name: str = None
    content: t.Optional[dict] = None  # optional structured payload
    payment_type: t.Optional[str] = None
    payment_amount: t.Optional[float] = None
    payment_description: t.Optional[str] = None
    payment_status: t.Optional[str] = None
    metadata: t.Optional[dict] = None

class QueryRequest(BaseModel):
    query: str
    customer_id: t.Optional[str] = None
    top_k: t.Optional[int] = None

class QueryResponse(BaseModel):
    answer: str
    prompt: str
    retrieved: t.List[dict]

class VectorSearchResponse(BaseModel):
    query: str
    results: t.List[dict]
    count: int
    search_type: str = "vector_semantic"

# ----- App & Weaviate client -----
app = FastAPI(title="MCP RAG Server (Weaviate + OpenRouter)")

def make_weaviate_client():
    # Use weaviate v4 connect_to_local() for local connections
    return weaviate.connect_to_local()

# We'll create a single persistent client
weaviate_client = make_weaviate_client()

# ----- Ensure schema exists -----
def ensure_schema():
    """
    Create a structured CustomerData collection if not exists.
    Fields chosen are simple and cover payments/login/KYC fields used in examples.
    """
    existing = weaviate_client.collections.list_all()
    if "CustomerData" in existing:
        return

    weaviate_client.collections.create(
        name="CustomerData",
        properties=[
            Property(name="customer_id", data_type=DataType.TEXT),
            Property(name="business_id", data_type=DataType.TEXT),
            Property(name="name", data_type=DataType.TEXT),
            Property(name="content_text", data_type=DataType.TEXT),

            # KYC/KYB
            Property(name="kyc_status", data_type=DataType.TEXT),
            Property(name="kyc_date", data_type=DataType.TEXT),

            # login
            Property(name="login_ip", data_type=DataType.TEXT),
            Property(name="login_device", data_type=DataType.TEXT),
            Property(name="login_status", data_type=DataType.TEXT),

            # payment
            Property(name="payment_type", data_type=DataType.TEXT),
            Property(name="payment_amount", data_type=DataType.NUMBER),
            Property(name="payment_description", data_type=DataType.TEXT),
            Property(name="payment_status", data_type=DataType.TEXT),
        ],
        # NOTE: this expects your Weaviate to have a vectorizer module enabled
        vector_config=Configure.Vectors.text2vec_model2vec()
    )

# Call at startup
ensure_schema()

# ----- Helper: call OpenRouter (simple wrapper using REST) -----
async def openrouter_chat_completion(prompt: str, model: str = OPENROUTER_MODEL) -> str:
    """
    Use OpenRouter's chat completion endpoint (OpenAI-compatible API).
    OpenRouter provides access to multiple LLM providers through a unified API.
    """
    print("Calling OpenRouter...")
    print(OPENROUTER_API_KEY)
    print(prompt)

    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "HTTP-Referer": "http://localhost:8000",  # Optional: your site URL
        "X-Title": "MCP RAG Server"  # Optional: your app name
    }
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You are an assistant that answers based only on provided context."},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 600,
        "temperature": 0.0
    }
    async with httpx.AsyncClient(timeout=30.0) as client:
        r = await client.post(url, headers=headers, json=payload)
        r.raise_for_status()
        data = r.json()
        # modern responses: data['choices'][0]['message']['content']
        return data["choices"][0]["message"]["content"].strip()

# ----- Ingest endpoint -----
@app.post("/ingest", status_code=201)
async def ingest(docs: t.List[IngestDoc]):
    """
    Bulk insert documents into the CustomerData collection.
    Each doc maps to collection properties. The 'content' field can be a nested dict,
    but we also store a text summary in 'content_text' for semantic search.
    """
    collection = weaviate_client.collections.get("CustomerData")
    to_insert = []
    for d in docs:
        # create a short textual summary (for semantic search) if not provided
        content_text = None
        if d.content:
            # naive summarization: join values to a text string
            if isinstance(d.content, dict):
                parts = []
                for k, v in d.content.items():
                    parts.append(f"{k}: {v}")
                content_text = ". ".join(parts)
            else:
                content_text = str(d.content)
        else:
            content_text = d.metadata.get("text") if d.metadata else None

        payload = {
            "customer_id": d.customer_id,
            "business_id": d.business_id,
            "name": d.name,
            "content_text": content_text or "",
            "kyc_status": d.metadata.get("kyc_status") if d.metadata else d.kyc_status,
            "kyc_date": d.metadata.get("kyc_date") if d.metadata else d.kyc_date,
            "login_ip": (d.metadata or {}).get("login_ip", None),
            "login_device": (d.metadata or {}).get("login_device", None),
            "login_status": (d.metadata or {}).get("login_status", None),
            "payment_type": d.payment_type,
            "payment_amount": d.payment_amount,
            "payment_description": d.payment_description,
            "payment_status": d.payment_status,
        }
        to_insert.append(payload)

    # Insert in batches (client.collections.get(...).data.insert_many)
    collection.data.insert_many(to_insert)
    return {"inserted": len(to_insert)}

# ----- Vector Search endpoint (Pure semantic search, no LLM) -----
@app.post("/vector-search", response_model=VectorSearchResponse)
async def vector_search(req: QueryRequest):
    """
    Pure vector/semantic search without LLM generation.

    This endpoint:
    1. Converts query to vector embedding (via text2vec-model2vec)
    2. Performs nearest neighbor search in Weaviate
    3. Returns top-k most semantically similar documents
    4. NO LLM generation - just raw vector search results

    Use this when you want:
    - Fast retrieval without AI generation
    - Raw similarity scores
    - Direct access to matched documents
    - Lower latency and cost (no LLM call)
    """
    collection = weaviate_client.collections.get("CustomerData")
    top_k = req.top_k or RETRIEVE_K

    # Build filters if customer_id provided
    if req.customer_id:
        filters = Filter.by_property("customer_id").equal(req.customer_id)
    else:
        filters = None

    # Pure vector search - no LLM involved
    try:
        if filters:
            results = collection.query.near_text(
                query=req.query,
                limit=top_k,
                filters=filters,
                return_properties=[
                    "customer_id", "name", "content_text",
                    "payment_type", "payment_amount", "payment_description", "payment_status",
                    "kyc_status", "kyc_date",
                    "login_ip", "login_device", "login_status"
                ],
                return_metadata=["distance"]  # Include similarity score
            )
        else:
            results = collection.query.near_text(
                query=req.query,
                limit=top_k,
                return_properties=[
                    "customer_id", "name", "content_text",
                    "payment_type", "payment_amount", "payment_description", "payment_status",
                    "kyc_status", "kyc_date",
                    "login_ip", "login_device", "login_status"
                ],
                return_metadata=["distance"]  # Include similarity score
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Vector search failed: {e}")

    # Format results with similarity scores
    search_results = []
    if results.objects:
        for obj in results.objects:
            result_item = obj.properties.copy()
            # Add metadata
            if obj.metadata.distance is not None:
                result_item["_similarity_score"] = 1 - obj.metadata.distance  # Convert distance to similarity
                result_item["_distance"] = obj.metadata.distance
            search_results.append(result_item)

    return VectorSearchResponse(
        query=req.query,
        results=search_results,
        count=len(search_results),
        search_type="vector_semantic"
    )

# ----- RAG Query endpoint (Vector search + LLM generation) -----
@app.post("/query", response_model=QueryResponse)
async def query_rag(req: QueryRequest):
    """
    RAG (Retrieval-Augmented Generation) endpoint.

    This endpoint combines:
    1. VECTOR SEARCH: Retrieves top-k semantically similar documents from Weaviate
    2. CONTEXT ASSEMBLY: Formats retrieved documents into readable context
    3. LLM GENERATION: Sends context + query to OpenRouter for natural language answer

    Returns:
    - AI-generated answer grounded in retrieved context
    - Source documents used to generate the answer

    Use this when you want:
    - Natural language answers to questions
    - Context-aware AI responses
    - Citations/sources for transparency
    - Complex reasoning over retrieved data
    """
    collection = weaviate_client.collections.get("CustomerData")
    top_k = req.top_k or RETRIEVE_K

    # ========== STEP 1: VECTOR SEARCH (RETRIEVAL) ==========
    # Build filters if customer_id provided
    if req.customer_id:
        filters = Filter.by_property("customer_id").equal(req.customer_id)
    else:
        filters = None

    # Perform semantic vector search
    # - Query is converted to embedding by text2vec-model2vec
    # - Nearest neighbor search finds semantically similar documents
    # - Results ranked by cosine similarity
    try:
        if filters:
            results = collection.query.near_text(query=req.query, limit=top_k, filters=filters, return_properties=[
                "customer_id", "name", "content_text",
                "payment_type", "payment_amount", "payment_description", "payment_status",
                "kyc_status", "login_ip", "login_device", "login_status"
            ])
        else:
            results = collection.query.near_text(query=req.query, limit=top_k, return_properties=[
                "customer_id", "name", "content_text",
                "payment_type", "payment_amount", "payment_description", "payment_status",
                "kyc_status", "login_ip", "login_device", "login_status"
            ])
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Weaviate query failed: {e}")

    # ========== STEP 2: CONTEXT ASSEMBLY (AUGMENTATION) ==========
    # Format retrieved documents into readable text context for the LLM
    retrieved_items = []
    context_pieces = []
    if results.objects:
        for obj in results.objects:
            props = obj.properties
            retrieved_items.append(props)
            piece_lines = []
            if props.get("customer_id"):
                piece_lines.append(f"customer_id: {props.get('customer_id')}")
            if props.get("name"):
                piece_lines.append(f"name: {props.get('name')}")
            if props.get("content_text"):
                piece_lines.append(f"content: {props.get('content_text')}")
            if props.get("payment_type"):
                piece_lines.append(f"payment: {props.get('payment_type')} {props.get('payment_amount')} {props.get('payment_status')} ({props.get('payment_description')})")
            if props.get("kyc_status"):
                piece_lines.append(f"KYC: {props.get('kyc_status')} on {props.get('kyc_date')}")
            if props.get("login_ip"):
                piece_lines.append(f"last_login: {props.get('login_ip')} device:{props.get('login_device')} status:{props.get('login_status')}")
            context_pieces.append("\n".join(piece_lines))
    else:
        context_pieces.append("No relevant documents found in vector DB.")

    context_text = "\n\n---\n\n".join(context_pieces)
    print("Assembled Context for LLM:")
    print(context_text)
    # ========== STEP 3: LLM GENERATION ==========
    # Send retrieved context + query to OpenRouter for natural language answer
    # The LLM is instructed to ONLY use the provided context (grounding)
    prompt = f"""
You are a fintech assistant. Use ONLY the context below to answer the user's question. If the answer is not contained in the context, say "I don't know."

CONTEXT:
{context_text}

QUESTION:
{req.query}

Return a short, precise answer and list which retrieved records (customer_id/payment_description) you used.
"""

    # Generate answer using OpenRouter LLM
    try:
        answer = await openrouter_chat_completion(prompt)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OpenRouter call failed: {e}")

    return QueryResponse(prompt=prompt,answer=answer, retrieved=retrieved_items)

# ----- lifecycle: close weaviate client on shutdown -----
@app.on_event("shutdown")
def shutdown_event():
    try:
        weaviate_client.close()
    except Exception:
        pass
