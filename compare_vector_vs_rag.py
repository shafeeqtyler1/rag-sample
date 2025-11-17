"""
Side-by-side comparison of Vector Search vs RAG
Demonstrates the difference between pure vector retrieval and RAG generation
"""

import requests
import json

BASE_URL = "http://localhost:8000"
VECTOR_SEARCH_URL = f"{BASE_URL}/vector-search"
RAG_QUERY_URL = f"{BASE_URL}/query"


def print_separator(title=""):
    """Print a visual separator"""
    if title:
        print(f"\n{'='*80}")
        print(f"{title:^80}")
        print(f"{'='*80}\n")
    else:
        print(f"\n{'-'*80}\n")


def compare_endpoints(query, customer_id=None, top_k=3):
    """
    Compare vector search vs RAG for the same query
    """
    print_separator(f"QUERY: {query}")

    payload = {"query": query, "top_k": top_k}
    if customer_id:
        payload["customer_id"] = customer_id
        print(f"FILTER: customer_id = {customer_id}\n")

    # ========== VECTOR SEARCH (NO LLM) ==========
    print("┌─────────────────────────────────────────────────────────────────────────────┐")
    print("│  METHOD 1: VECTOR SEARCH (Pure Semantic Retrieval)                         │")
    print("│  - Converts query to embedding                                              │")
    print("│  - Finds semantically similar documents                                     │")
    print("│  - Returns raw results with similarity scores                               │")
    print("│  - NO LLM generation                                                         │")
    print("└─────────────────────────────────────────────────────────────────────────────┘\n")

    try:
        response = requests.post(VECTOR_SEARCH_URL, json=payload)
        response.raise_for_status()
        vector_result = response.json()

        print(f"Search Type: {vector_result['search_type']}")
        print(f"Results Found: {vector_result['count']}\n")

        for idx, doc in enumerate(vector_result['results'], 1):
            similarity = doc.get('_similarity_score', 'N/A')
            distance = doc.get('_distance', 'N/A')

            print(f"[{idx}] Similarity Score: {similarity:.4f} | Distance: {distance:.4f}")
            print(f"    Customer: {doc.get('customer_id')} - {doc.get('name')}")

            if doc.get('payment_type'):
                print(f"    Payment: {doc.get('payment_type')} - ${doc.get('payment_amount')}")
                print(f"    Status: {doc.get('payment_status')}")
                print(f"    Description: {doc.get('payment_description')}")

            if doc.get('kyc_status'):
                print(f"    KYC: {doc.get('kyc_status')} ({doc.get('kyc_date')})")

            if doc.get('login_ip'):
                print(f"    Login: {doc.get('login_status')} from {doc.get('login_ip')}")

            print()

        print("➜ OUTPUT: Raw structured data with similarity scores")
        print("➜ USER MUST: Manually interpret and connect the information\n")

    except Exception as e:
        print(f"✗ Vector search failed: {e}\n")

    print_separator()

    # ========== RAG (VECTOR + LLM) ==========
    print("┌─────────────────────────────────────────────────────────────────────────────┐")
    print("│  METHOD 2: RAG (Retrieval-Augmented Generation)                            │")
    print("│  - Step 1: Vector search (same as above)                                    │")
    print("│  - Step 2: Format results as context                                        │")
    print("│  - Step 3: LLM generates natural language answer                            │")
    print("│  - Returns both answer and source documents                                 │")
    print("└─────────────────────────────────────────────────────────────────────────────┘\n")

    try:
        response = requests.post(RAG_QUERY_URL, json=payload)
        response.raise_for_status()
        rag_result = response.json()

        print("🤖 AI-GENERATED ANSWER:")
        print(f"{'-'*80}")
        print(rag_result['answer'])
        print(f"{'-'*80}\n")

        print(f"📄 SOURCE DOCUMENTS USED ({len(rag_result['retrieved'])}):\n")
        for idx, doc in enumerate(rag_result['retrieved'], 1):
            print(f"[{idx}] {doc.get('customer_id')} - {doc.get('name')}")
            if doc.get('payment_type'):
                print(f"    Payment: {doc.get('payment_type')} - ${doc.get('payment_amount')} - {doc.get('payment_status')}")

        print("\n➜ OUTPUT: Human-readable answer with context citations")
        print("➜ USER GETS: Direct answer without manual data interpretation\n")

    except Exception as e:
        print(f"✗ RAG query failed: {e}\n")


def main():
    print("\n" + "🔬" * 40)
    print("VECTOR SEARCH vs RAG - SIDE BY SIDE COMPARISON")
    print("🔬" * 40)

    print("""
This script demonstrates the difference between:

1. VECTOR SEARCH: Pure semantic retrieval without AI generation
   - Fast (no LLM latency)
   - Cheap (no LLM costs)
   - Returns raw data
   - User must interpret results

2. RAG: Vector search + LLM generation
   - Slower (LLM latency ~500-2000ms)
   - Costs LLM tokens
   - Returns natural language answers
   - AI interprets and synthesizes results
    """)

    # Example 1: Payment Status Query
    print_separator("EXAMPLE 1: Payment Status Query")
    compare_endpoints(
        query="Show me failed or unsuccessful payments",
        top_k=3
    )

    # Example 2: Customer-Specific Query
    print_separator("EXAMPLE 2: Customer-Specific Query")
    compare_endpoints(
        query="What payment activity and login history do we have?",
        customer_id="CUST-1001",
        top_k=5
    )

    # Example 3: Compliance Query
    print_separator("EXAMPLE 3: Compliance Query")
    compare_endpoints(
        query="Which customers have verified identity?",
        top_k=5
    )

    # Example 4: High-Value Transactions
    print_separator("EXAMPLE 4: High-Value Query")
    compare_endpoints(
        query="Show me large payments over five thousand dollars",
        top_k=3
    )

    # Summary
    print_separator("SUMMARY: When to Use Each Approach")
    print("""
┌─────────────────────────┬────────────────────────────────────────────────────┐
│ USE VECTOR SEARCH WHEN  │ USE RAG WHEN                                       │
├─────────────────────────┼────────────────────────────────────────────────────┤
│ • Need fast responses   │ • Users want natural language answers              │
│ • Building your own UI  │ • Complex multi-document synthesis needed          │
│ • Want raw data/scores  │ • Need reasoning over retrieved data               │
│ • Cost optimization     │ • User-facing Q&A applications                     │
│ • Batch processing      │ • Customer support chatbots                        │
│ • Data exploration      │ • Executive summaries/reports                      │
└─────────────────────────┴────────────────────────────────────────────────────┘

PERFORMANCE COMPARISON:
┌──────────────────┬─────────────────┬────────────────┬────────────────────┐
│                  │ Latency         │ Cost/Query     │ Output Format      │
├──────────────────┼─────────────────┼────────────────┼────────────────────┤
│ Vector Search    │ 10-50ms         │ $0.00          │ JSON (structured)  │
│ RAG              │ 500-2000ms      │ $0.0001-0.01   │ Natural language   │
└──────────────────┴─────────────────┴────────────────┴────────────────────┘

API ENDPOINTS:
• Vector Search: POST /vector-search
• RAG:           POST /query
    """)

    print("✅" * 40)
    print("COMPARISON COMPLETE!")
    print("✅" * 40 + "\n")


if __name__ == "__main__":
    main()
