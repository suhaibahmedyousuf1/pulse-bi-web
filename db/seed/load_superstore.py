import pandas as pd
from sqlalchemy import create_engine, text

#db connection
DB_URL = "postgresql://appuser:apppass@localhost:5432/dashboard"
engine = create_engine(DB_URL)

#define normalized schema (required for LLM to understand joins)
schema_sql = """
DROP TABLE IF EXISTS order_items, orders, products, states, regions, customers CASCADE;

CREATE TABLE customers (
    id VARCHAR PRIMARY KEY,
    customer_name VARCHAR,
    segment VARCHAR
);

CREATE TABLE regions (
    id SERIAL PRIMARY KEY,
    region_name VARCHAR UNIQUE
);

CREATE TABLE states (
    id SERIAL PRIMARY KEY,
    state VARCHAR,
    city VARCHAR,
    postal_code VARCHAR,
    region_id INTEGER REFERENCES regions(id)
);

CREATE TABLE products (
    id VARCHAR PRIMARY KEY,
    product_name VARCHAR,
    category VARCHAR,
    sub_category VARCHAR
);

CREATE TABLE orders (
    id VARCHAR PRIMARY KEY,
    order_date DATE,
    ship_date DATE,
    ship_mode VARCHAR,
    customer_id VARCHAR REFERENCES customers(id),
    state_id INTEGER REFERENCES states(id)
);

CREATE TABLE order_items (
    id SERIAL PRIMARY KEY,
    order_id VARCHAR REFERENCES orders(id),
    product_id VARCHAR REFERENCES products(id),
    sales FLOAT,
    quantity INTEGER,
    discount FLOAT,
    profit FLOAT
);
"""

print("Creating database schema...")
with engine.begin() as conn:
    conn.execute(text(schema_sql))

#load and clean the flat csv
print("Loading CSV...")
df = pd.read_csv("db/seed/superstore.csv", encoding="windows-1252") 
df.columns = df.columns.str.lower().str.replace(' ', '_').str.replace('-', '_')

#fix date formats
df['order_date'] = pd.to_datetime(df['order_date'], format='mixed')
df['ship_date'] = pd.to_datetime(df['ship_date'], format='mixed')

#normalize and insert data

#custoemrs
customers = df[['customer_id', 'customer_name', 'segment']].drop_duplicates().rename(columns={'customer_id': 'id'})
customers.to_sql('customers', engine, if_exists='append', index=False)
print(f"Inserted {len(customers)} customers.")

#regions
regions = df[['region']].drop_duplicates().rename(columns={'region': 'region_name'})
regions.to_sql('regions', engine, if_exists='append', index=False)
print(f"Inserted {len(regions)} regions.")

#fetch generated region IDs to map to states
regions_db = pd.read_sql("SELECT id as region_id, region_name as region FROM regions", engine)
df = df.merge(regions_db, on='region', how='left')

#states
states = df[['state', 'city', 'postal_code', 'region_id']].drop_duplicates()
states.insert(0, 'id', range(1, 1 + len(states))) # Generate state IDs
states.to_sql('states', engine, if_exists='append', index=False)
print(f"Inserted {len(states)} states/cities.")

#merge state IDs back to the main dataframe
states_for_merge = states.rename(columns={'id': 'state_id'})
df = df.merge(states_for_merge, on=['state', 'city', 'postal_code', 'region_id'], how='left')

#products
products = df[['product_id', 'product_name', 'category', 'sub_category']].drop_duplicates(subset=['product_id']).rename(columns={'product_id': 'id'})
products.to_sql('products', engine, if_exists='append', index=False)
print(f"Inserted {len(products)} products.")

#orders
#drop duplicates because a single order has multiple items in the CSV
orders = df[['order_id', 'order_date', 'ship_date', 'ship_mode', 'customer_id', 'state_id']].drop_duplicates(subset=['order_id']).rename(columns={'order_id': 'id'})
orders.to_sql('orders', engine, if_exists='append', index=False)
print(f"Inserted {len(orders)} unique orders.")

#order items 
order_items = df[['order_id', 'product_id', 'sales', 'quantity', 'discount', 'profit']]
order_items.to_sql('order_items', engine, if_exists='append', index=False)
print(f"Inserted {len(order_items)} order items.")

print("Normalization and import complete!")