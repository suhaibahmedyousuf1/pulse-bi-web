from app.db.session import SessionLocal
from app.models.platform import SchemaRegistry

# The metadata dictionary teaching the AI about your database
REGISTRY_DATA = [
    # Metrics (Numbers to calculate)
    {"table": "order_items", "column": "sales", "type": "float", "role": "metric", "label": "Sales Revenue", "desc": "Total sales revenue in USD."},
    {"table": "order_items", "column": "profit", "type": "float", "role": "metric", "label": "Profit", "desc": "Total profit in USD. Can be negative."},
    {"table": "order_items", "column": "quantity", "type": "integer", "role": "metric", "label": "Quantity", "desc": "Number of items purchased."},
    
    # Dimensions (Things to group by)
    {"table": "customers", "column": "customer_name", "type": "string", "role": "dimension", "label": "Customer Name", "desc": "First and last name of the buyer."},
    {"table": "products", "column": "category", "type": "string", "role": "dimension", "label": "Product Category", "desc": "High-level grouping like Furniture or Technology."},
    {"table": "orders", "column": "order_date", "type": "date", "role": "dimension", "label": "Order Date", "desc": "The date the purchase was made."},
    
    # Identifiers (Keys for joining)
    {"table": "orders", "column": "customer_id", "type": "string", "role": "id", "label": "Customer ID", "desc": "Foreign key linking to customers table."}
]

def seed_registry():
    db = SessionLocal()
    try:
        # Clear existing entries to prevent duplicates if run twice
        db.query(SchemaRegistry).delete()
        
        # Insert new metadata
        for item in REGISTRY_DATA:
            record = SchemaRegistry(
                table_name=item["table"],
                column_name=item["column"],
                data_type=item["type"],
                semantic_role=item["role"],
                friendly_label=item["label"],
                description=item["desc"]
            )
            db.add(record)
        
        db.commit()
        print("Successfully seeded the Schema Registry!")
    except Exception as e:
        db.rollback()
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed_registry()