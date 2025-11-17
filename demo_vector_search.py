"""
Direct Vector Search Demonstration using Weaviate
This shows how vector embeddings work for semantic search
"""

import weaviate
from weaviate.classes.query import Filter
from weaviate.classes.config import Configure, DataType, Property


def demo_vector_search():
    """Demonstrate pure vector search capabilities"""

    print("=" * 80)
    print("VECTOR SEARCH DEMONSTRATION")
    print("=" * 80)
    print("\nConnecting to Weaviate...\n")

    # Connect to local Weaviate
    with weaviate.connect_to_local() as client:

        # Get the CustomerData collection
        collection = client.collections.get("CustomerData")

        print("✓ Connected to Weaviate")
        print("✓ Collection: CustomerData\n")

        # Example 1: Semantic search for payment status
        print("=" * 80)
        print("EXAMPLE 1: Semantic Search - 'transactions that didn't succeed'")
        print("=" * 80)
        print("Query: 'transactions that didn't succeed'")
        print("Vector DB understands this means: Failed payments\n")

        results = collection.query.near_text(
            query="transactions that didn't succeed",
            limit=3,
            return_properties=[
                "customer_id", "name", "payment_type",
                "payment_amount", "payment_description", "payment_status"
            ]
        )

        print("Vector Search Results (by semantic similarity):")
        for i, obj in enumerate(results.objects, 1):
            props = obj.properties
            print(f"\n[{i}] Match Score: {1 - obj.metadata.distance if obj.metadata.distance else 'N/A':.4f}")
            print(f"    Customer: {props.get('customer_id')} - {props.get('name')}")
            print(f"    Payment: {props.get('payment_type')} - ${props.get('payment_amount')}")
            print(f"    Status: {props.get('payment_status')} ← Matched semantically!")
            print(f"    Description: {props.get('payment_description')}")

        # Example 2: Semantic search for high-value transactions
        print("\n" + "=" * 80)
        print("EXAMPLE 2: Semantic Search - 'large money transfers'")
        print("=" * 80)
        print("Query: 'large money transfers'")
        print("Vector DB understands: High-value payments\n")

        results = collection.query.near_text(
            query="large money transfers",
            limit=3,
            return_properties=[
                "customer_id", "name", "payment_type",
                "payment_amount", "payment_description", "payment_status"
            ]
        )

        print("Vector Search Results (ranked by semantic similarity):")
        for i, obj in enumerate(results.objects, 1):
            props = obj.properties
            print(f"\n[{i}] Semantic Match Confidence: {1 - obj.metadata.distance if obj.metadata.distance else 'N/A':.4f}")
            print(f"    Customer: {props.get('customer_id')} - {props.get('name')}")
            print(f"    Amount: ${props.get('payment_amount')} ← Vector search ranked by amount relevance")
            print(f"    Type: {props.get('payment_type')}")
            print(f"    Description: {props.get('payment_description')}")

        # Example 3: Semantic search + Filter
        print("\n" + "=" * 80)
        print("EXAMPLE 3: Vector Search + Metadata Filter")
        print("=" * 80)
        print("Query: 'payment activity' + Filter: customer_id = 'CUST-1001'")
        print("Combines: Semantic similarity + Exact match filtering\n")

        results = collection.query.near_text(
            query="payment activity",
            limit=5,
            filters=Filter.by_property("customer_id").equal("CUST-1001"),
            return_properties=[
                "customer_id", "name", "payment_type",
                "payment_amount", "payment_description", "payment_status",
                "login_status"
            ]
        )

        print("Vector Search Results (filtered by customer):")
        for i, obj in enumerate(results.objects, 1):
            props = obj.properties
            print(f"\n[{i}] Customer: {props.get('customer_id')}")
            print(f"    Payment: ${props.get('payment_amount')} - {props.get('payment_type')}")
            print(f"    Status: {props.get('payment_status')}")
            print(f"    Login: {props.get('login_status')}")

        # Example 4: Security-related semantic search
        print("\n" + "=" * 80)
        print("EXAMPLE 4: Semantic Search - 'authentication problems'")
        print("=" * 80)
        print("Query: 'authentication problems'")
        print("Vector DB maps to: Failed logins, security issues\n")

        results = collection.query.near_text(
            query="authentication problems",
            limit=3,
            return_properties=[
                "customer_id", "name", "login_ip",
                "login_device", "login_status"
            ]
        )

        print("Vector Search Results (security-related):")
        for i, obj in enumerate(results.objects, 1):
            props = obj.properties
            if props.get('login_ip'):
                print(f"\n[{i}] Customer: {props.get('customer_id')} - {props.get('name')}")
                print(f"    Login IP: {props.get('login_ip')}")
                print(f"    Device: {props.get('login_device')}")
                print(f"    Status: {props.get('login_status')} ← Semantically matched to 'problems'")

        # Example 5: Verification/compliance queries
        print("\n" + "=" * 80)
        print("EXAMPLE 5: Semantic Search - 'verified identity'")
        print("=" * 80)
        print("Query: 'verified identity'")
        print("Vector DB understands: KYC status, verification\n")

        results = collection.query.near_text(
            query="verified identity",
            limit=5,
            return_properties=[
                "customer_id", "name", "kyc_status", "kyc_date"
            ]
        )

        print("Vector Search Results (compliance-related):")
        for i, obj in enumerate(results.objects, 1):
            props = obj.properties
            if props.get('kyc_status'):
                print(f"\n[{i}] Customer: {props.get('customer_id')} - {props.get('name')}")
                print(f"    KYC Status: {props.get('kyc_status')} ← Semantically matched")
                print(f"    Verified: {props.get('kyc_date')}")

        # Show how vectors work
        print("\n" + "=" * 80)
        print("HOW VECTOR SEARCH WORKS")
        print("=" * 80)
        print("""
1. TEXT → VECTOR (Embedding):
   - "failed payment" → [0.23, -0.45, 0.67, ..., 0.12] (768 dimensions)
   - "unsuccessful transaction" → [0.25, -0.43, 0.65, ..., 0.14] (768 dimensions)
   - These vectors are CLOSE in vector space (similar meaning)

2. SEMANTIC SIMILARITY (Cosine Distance):
   - Vector distance = measure of semantic similarity
   - Closer vectors = more similar meaning
   - Finds matches even with different words

3. ADVANTAGES:
   ✓ Understands synonyms: "failed" = "unsuccessful" = "didn't work"
   ✓ Captures context: "large transfer" finds high-amount payments
   ✓ Multi-lingual: Works across languages (if model supports)
   ✓ Fuzzy matching: Handles typos and variations

4. VS TRADITIONAL SEARCH:
   Traditional (keyword): "failed payment" only matches exact words
   Vector (semantic): "didn't go through" matches "failed payment"
        """)

        print("\n" + "=" * 80)
        print("VECTOR SPACE VISUALIZATION (Conceptual)")
        print("=" * 80)
        print("""
In high-dimensional space, similar concepts cluster together:

    [Failed Payments Cluster]
         • "payment failed"
         • "unsuccessful transaction"
         • "didn't go through"

    [High-Value Cluster]
         • "large transfer"
         • "big payment"
         • "over $10,000"

    [Verification Cluster]
         • "KYC verified"
         • "identity confirmed"
         • "passed verification"

Your query vector is compared to all document vectors,
and the closest matches are returned (nearest neighbors).
        """)


def main():
    print("\n" + "🔍" * 40)
    print("WEAVIATE VECTOR SEARCH DEMONSTRATION")
    print("🔍" * 40 + "\n")

    print("This demonstrates pure vector/semantic search capabilities")
    print("(Before the RAG/LLM generation step)\n")

    try:
        demo_vector_search()

        print("\n" + "=" * 80)
        print("✅ DEMO COMPLETE")
        print("=" * 80)
        print("\nNext: Run 'python test_rag_query.py' to see RAG in action!")
        print("(Vector Search + LLM Generation)\n")

    except Exception as e:
        print(f"\n✗ Error: {e}")
        print("\nMake sure:")
        print("  1. Weaviate is running: docker-compose up -d")
        print("  2. Data is ingested: python test_rag_query.py")


if __name__ == "__main__":
    main()
