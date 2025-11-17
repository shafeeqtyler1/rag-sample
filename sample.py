import weaviate
from weaviate.classes.config import Configure, DataType, Property
from weaviate.classes.query import Filter

# ------- CONNECT SAFELY -------
with weaviate.connect_to_local() as client:

    # ------- DELETE IF EXISTS -------
    existing = client.collections.list_all()
    if "CustomerData" in existing:
        client.collections.delete("CustomerData")

    # ------- CREATE COLLECTION WITH STRUCTURED FIELDS -------
    client.collections.create(
        name="CustomerData",
        properties=[
            Property(name="customer_id", data_type=DataType.TEXT),
            Property(name="name", data_type=DataType.TEXT),
            Property(name="kyc_status", data_type=DataType.TEXT),
            Property(name="kyc_date", data_type=DataType.TEXT),

            # Login fields
            Property(name="login_ip", data_type=DataType.TEXT),
            Property(name="login_device", data_type=DataType.TEXT),
            Property(name="login_status", data_type=DataType.TEXT),

            # Payment fields
            Property(name="payment_type", data_type=DataType.TEXT),
            Property(name="payment_amount", data_type=DataType.NUMBER),
            Property(name="payment_description", data_type=DataType.TEXT),
            Property(name="payment_status", data_type=DataType.TEXT),
        ],
        vector_config=Configure.Vectors.text2vec_model2vec()  # Auto embedding
    )

    customers = client.collections.get("CustomerData")

    # ------- INSERT DATA -------
    customers.data.insert_many([
        {
            "customer_id": "CUST-1001",
            "name": "John Mathew",
            "kyc_status": "Verified",
            "kyc_date": "2025-01-10",
            "login_ip": "172.16.10.45",
            "login_device": "Chrome - Windows",
            "login_status": "Success",
            "payment_type": "ACH Debit",
            "payment_amount": 250,
            "payment_description": "Utility bill payment",
            "payment_status": "Completed"
        },
        {
            "customer_id": "CUST-2001",
            "name": "BrightWave Technologies LLC",
            "kyc_status": "KYB Verified",
            "kyc_date": "2025-02-04",
            "login_ip": "",
            "login_device": "",
            "login_status": "",
            "payment_type": "Virtual Card",
            "payment_amount": 8950.50,
            "payment_description": "AWS Cloud Services",
            "payment_status": "Completed"
        },
        {
            "customer_id": "CUST-1001",
            "name": "John Mathew",
            "kyc_status": "Verified",
            "kyc_date": "2025-01-10",
            "login_ip": "172.16.10.45",
            "login_device": "Chrome - Windows",
            "login_status": "Failed",
            "payment_type": "Wire Transfer",
            "payment_amount": 1200,
            "payment_description": "Vendor Payment",
            "payment_status": "Pending"
        }
    ])

    print("\n✔ Data inserted successfully!\n")

    # ------- QUERY: FETCH ONLY PAYMENT DATA FOR A CUSTOMER -------
    print("🔍 Payment records for customer CUST-1001:")

    result = customers.query.fetch_objects(
        filters=Filter.by_property("customer_id").equal("CUST-1001"),
        return_properties=[
            "customer_id",
            "payment_type",
            "payment_amount",
            "payment_description",
            "payment_status"
        ]
    )

    for obj in result.objects:
        print(obj.properties)

    print("\n✔ Query completed successfully!")
