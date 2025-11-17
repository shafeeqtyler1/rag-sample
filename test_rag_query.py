"""
Test script demonstrating RAG (Retrieval-Augmented Generation) with Vector Search
This script shows:
1. Pure vector search (semantic similarity)
2. RAG query (vector retrieval + LLM generation)
"""

import requests
import json
from typing import List, Dict

# API Configuration
BASE_URL = "http://localhost:8000"
INGEST_URL = f"{BASE_URL}/ingest"
QUERY_URL = f"{BASE_URL}/query"


def ingest_sample_data():
    """Ingest sample customer data into vector database"""
    print("=" * 80)
    print("STEP 1: INGESTING SAMPLE DATA")
    print("=" * 80)

    sample_data = [
        {
            "customer_id": "CUST-1001",
            "name": "John Mathew",
            "payment_type": "ACH Debit",
            "payment_amount": 250.00,
            "payment_description": "Utility bill payment",
            "payment_status": "Completed",
            "metadata": {
                "kyc_status": "Verified",
                "kyc_date": "2025-01-10",
                "login_ip": "172.16.10.45",
                "login_device": "Chrome - Windows",
                "login_status": "Success"
            }
        },
        {
            "customer_id": "CUST-2001",
            "business_id": "BUS-5001",
            "name": "BrightWave Technologies LLC",
            "payment_type": "Virtual Card",
            "payment_amount": 8950.50,
            "payment_description": "AWS Cloud Services",
            "payment_status": "Completed",
            "metadata": {
                "kyc_status": "KYB Verified",
                "kyc_date": "2025-02-04"
            }
        },
        {
            "customer_id": "CUST-1001",
            "name": "John Mathew",
            "payment_type": "Wire Transfer",
            "payment_amount": 1200.00,
            "payment_description": "Vendor Payment",
            "payment_status": "Pending",
            "metadata": {
                "kyc_status": "Verified",
                "kyc_date": "2025-01-10",
                "login_ip": "172.16.10.45",
                "login_device": "Chrome - Windows",
                "login_status": "Failed"
            }
        },
        {
            "customer_id": "CUST-3001",
            "name": "Sarah Johnson",
            "payment_type": "ACH Credit",
            "payment_amount": 5000.00,
            "payment_description": "Investment deposit",
            "payment_status": "Completed",
            "metadata": {
                "kyc_status": "Verified",
                "kyc_date": "2025-01-20",
                "login_ip": "192.168.1.100",
                "login_device": "Safari - MacOS",
                "login_status": "Success"
            }
        },
        {
            "customer_id": "CUST-4001",
            "name": "David Lee",
            "payment_type": "Virtual Card",
            "payment_amount": 750.00,
            "payment_description": "Office supplies purchase",
            "payment_status": "Failed",
            "metadata": {
                "kyc_status": "Pending",
                "kyc_date": "2025-02-10",
                "login_ip": "10.0.0.50",
                "login_device": "Firefox - Linux",
                "login_status": "Success"
            }
        },
        {
            "customer_id": "CUST-5001",
            "name": "Emily Rodriguez",
            "payment_type": "ACH Debit",
            "payment_amount": 15000.00,
            "payment_description": "Property tax payment",
            "payment_status": "Completed",
            "metadata": {
                "kyc_status": "Verified",
                "kyc_date": "2025-01-05",
                "login_ip": "203.0.113.42",
                "login_device": "Edge - Windows",
                "login_status": "Success"
            }
        }
    ]

    try:
        response = requests.post(INGEST_URL, json=sample_data)
        response.raise_for_status()
        result = response.json()
        print(f"✓ Successfully ingested {result['inserted']} documents")
        print(f"✓ Data is now vectorized and searchable\n")
        return True
    except Exception as e:
        print(f"✗ Error ingesting data: {e}")
        return False


def run_vector_rag_query(query: str, customer_id: str = None, top_k: int = 3):
    """
    Run a RAG query that combines:
    1. Vector search (semantic similarity in Weaviate)
    2. LLM generation (context-aware answer from OpenRouter)
    """
    print("=" * 80)
    print(f"QUERY: {query}")
    if customer_id:
        print(f"FILTER: customer_id = {customer_id}")
    print(f"RETRIEVE: Top {top_k} semantically similar documents")
    print("=" * 80)

    payload = {
        "query": query,
        "top_k": top_k
    }

    if customer_id:
        payload["customer_id"] = customer_id

    try:
        response = requests.post(QUERY_URL, json=payload)
        response.raise_for_status()
        result = response.json()

        # Display vector search results
        print("\n📊 VECTOR SEARCH RESULTS (Semantic Similarity):")
        print("-" * 80)
        for idx, doc in enumerate(result['retrieved'], 1):
            print(f"\n[{idx}] Similarity Match:")
            print(f"  Customer: {doc.get('customer_id')} - {doc.get('name')}")
            if doc.get('payment_type'):
                print(f"  Payment: {doc.get('payment_type')} - ${doc.get('payment_amount')} - {doc.get('payment_status')}")
                print(f"  Description: {doc.get('payment_description')}")
            if doc.get('kyc_status'):
                print(f"  KYC: {doc.get('kyc_status')} ({doc.get('kyc_date')})")
            if doc.get('login_ip'):
                print(f"  Login: {doc.get('login_ip')} - {doc.get('login_device')} - {doc.get('login_status')}")

        # Display RAG answer
        print("\n" + "=" * 80)
        print("🤖 RAG ANSWER (LLM Generated from Retrieved Context):")
        print("=" * 80)
        print(result['answer'])
        print("\n")

        return result

    except Exception as e:
        print(f"✗ Error running query: {e}")
        return None


def demonstrate_semantic_search():
    """Demonstrate how vector search finds semantically similar content"""
    print("\n" + "=" * 80)
    print("DEMONSTRATION: SEMANTIC SEARCH vs KEYWORD SEARCH")
    print("=" * 80)
    print("Vector embeddings understand MEANING, not just keywords\n")

    # Example 1: Semantic understanding
    print("Example 1: Query uses different words but same meaning")
    run_vector_rag_query(
        query="Show me transactions that didn't go through",  # Semantic: "failed"
        top_k=3
    )

    # Example 2: Filtered semantic search
    print("\n" + "=" * 80)
    print("Example 2: Semantic search + Customer filter")
    run_vector_rag_query(
        query="What financial activity happened recently?",
        customer_id="CUST-1001",
        top_k=5
    )

    # Example 3: High-level concept matching
    print("\n" + "=" * 80)
    print("Example 3: Concept-level matching (compliance/verification)")
    run_vector_rag_query(
        query="Which customers passed identity verification?",
        top_k=5
    )

    # Example 4: Amount-based semantic search
    print("\n" + "=" * 80)
    print("Example 4: Value-based queries")
    run_vector_rag_query(
        query="Show me large transactions over ten thousand dollars",
        top_k=3
    )

    # Example 5: Security-related query
    print("\n" + "=" * 80)
    print("Example 5: Security and access patterns")
    run_vector_rag_query(
        query="Were there any authentication issues or login problems?",
        top_k=3
    )


def compare_with_without_rag():
    """Show the difference between raw vector results and RAG-enhanced answers"""
    print("\n" + "=" * 80)
    print("COMPARISON: Vector Search vs RAG (Vector + LLM)")
    print("=" * 80)

    print("\nScenario: Complex multi-part question")
    print("Question: 'What is John Mathew's payment history and login status?'\n")

    print("WITHOUT RAG (Vector Search Only):")
    print("  → Returns: Raw customer records with payment and login data")
    print("  → User must: Manually read through JSON and connect the dots\n")

    print("WITH RAG (Vector Search + LLM):")
    print("  → Returns: Natural language answer synthesizing all relevant data")
    print("  → User gets: Direct answer with context and citations\n")

    run_vector_rag_query(
        query="What is John Mathew's payment history and login status?",
        customer_id="CUST-1001",
        top_k=5
    )


def main():
    """Main execution flow"""
    print("\n" + "🚀" * 40)
    print("MCP RAG SERVER - VECTOR SEARCH + RAG DEMONSTRATION")
    print("🚀" * 40 + "\n")

    print("This demo shows how the MCP server combines:")
    print("  1. VECTOR SEARCH: Semantic similarity using embeddings")
    print("  2. RAG: Retrieval-Augmented Generation with LLM\n")

    # Step 1: Ingest data
    if not ingest_sample_data():
        print("Failed to ingest data. Exiting.")
        return

    # Step 2: Demonstrate semantic search capabilities
    demonstrate_semantic_search()

    # Step 3: Compare vector-only vs RAG
    compare_with_without_rag()

    print("\n" + "=" * 80)
    print("SUMMARY: How It Works")
    print("=" * 80)
    print("""
1. VECTORIZATION (Weaviate + text2vec-model2vec):
   - Customer data is converted to high-dimensional vectors
   - Similar meanings cluster together in vector space
   - Enables semantic search beyond keyword matching

2. VECTOR SEARCH (Semantic Retrieval):
   - User query is vectorized
   - Nearest neighbor search finds similar documents
   - Returns top-k most relevant matches by cosine similarity

3. RAG (Retrieval-Augmented Generation):
   - Retrieved documents become "context"
   - Context + query sent to OpenRouter LLM
   - LLM generates natural language answer grounded in context
   - Answer cites specific retrieved records

BENEFITS:
✓ Understands user intent, not just keywords
✓ Finds relevant data even with different terminology
✓ Generates human-readable answers
✓ Provides source citations for transparency
✓ Handles complex multi-part queries
    """)

    print("\n" + "✅" * 40)
    print("DEMO COMPLETE!")
    print("✅" * 40 + "\n")


if __name__ == "__main__":
    main()
