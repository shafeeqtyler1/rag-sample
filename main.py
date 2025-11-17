import weaviate
from weaviate.classes.config import Configure, DataType, Property
from weaviate.classes.query import Filter

# ------- CONNECT SAFELY -------
with weaviate.connect_to_local() as client:

    # ------- DELETE IF EXISTS -------
    # existing = [c.name for c in client.collections.list_all()]
    # if "Article" in existing:
    #     client.collections.delete("Article")

    # # ------- CREATE COLLECTION -------
    # client.collections.create(
    #     name="Article",
    #     properties=[
    #         Property(name="content", data_type=DataType.TEXT)
    #     ],
    #     vector_config=Configure.Vectors.text2vec_model2vec()  # Auto embed
    # )

    articles = client.collections.get("Article")

    # ------- INSERT DATA -------
    # articles.data.insert_many([
    #     {"content": "Vector databases enable semantic search"},
    #     {"content": "Machine learning models generate embeddings"},
    #     {"content": "Weaviate supports hybrid search capabilities"},
    # ])

    articles.data.insert_many([
    {
        "content": {
            "customer_id": "CUST-1001",
            "name": "John Mathew",
            "kyc_status": "Verified",
            "kyc_date": "2025-01-10",
            "login_activity": {
                "last_login_ip": "172.16.10.45",
                "device": "Chrome - Windows",
                "status": "Success"
            },
            "payment_activity": {
                "type": "ACH Debit",
                "amount": 250,
                "description": "Utility bill payment",
                "status": "Completed"
            }
        }
    },
    {
        "content": {
            "business_id": "BUS-2001",
            "business_name": "BrightWave Technologies LLC",
            "kyb_status": "Verified",
            "kyb_date": "2025-02-04",
            "beneficial_owners": [
                {"name": "Sarah Johnson", "ownership": "60%"},
                {"name": "David Lee", "ownership": "40%"}
            ],
            "payment_activity": {
                "type": "Virtual Card",
                "amount": 8950.50,
                "description": "AWS Cloud Services",
                "status": "Completed"
            }
        }
    },
    {
        "content": {
            "customer_id": "CUST-1001",
            "login_attempts": [
                {"status": "Failed", "reason": "Wrong password"},
                {"status": "Success"}
            ],
            "payment_queue": {
                "type": "Wire Transfer",
                "amount": 1200,
                "status": "Pending",
                "purpose": "Vendor Payment"
            },
            "risk_assessment": "Normal Activity"
        }
    },
    {
        "content": {
            "customer_id": "CUST-2001",
            "transaction": {
                "type": "Virtual Card",
                "amount": 8950.50,
                "merchant": "Amazon AWS",
                "status": "Completed"
            },
            "kyb_info": {
                "business_type": "Software Services",
                "country": "US",
                "verification_status": "Verified"
            }
        }
    },
    {
        "content": {
            "customer_id": "CUST-1001",
            "kyc_documents": [
                {"type": "Passport", "status": "Verified"},
                {"type": "Address Proof", "status": "Verified"}
            ],
            "account_info": {
                "status": "Active",
                "balance": 5400.75
            }
        }
    }
])


    # print("\n✔ Data inserted successfully\n")

    # # ------- SEMANTIC SEARCH -------
    # print("🔍 Semantic Search Result:")
    # semantic = articles.query.near_text(
    #     query="search by meaning",
    #     limit=1
    # )
    # print(semantic.objects[0].properties["content"])

    # # ------- EXACT MATCH FILTER -------
    # print("\n🔍 Exact Match Search Result:")
    # exact = articles.query.fetch_objects(
    #     filters=Filter.by_property("content").equal(
    #         "Machine learning embeddings"
    #     )
    # )

    # for obj in exact.objects:
    #     print(obj.properties["content"])


    result = articles.query.fetch_objects(
        filters=Filter.by_property("content.customer_id").equal("CUST-1001"),
        return_properties=["content.payment_activity"]
    )

    for obj in result.objects:
        print(obj.properties["content"]["payment_activity"])

    print("\n✔ All done without errors!")
