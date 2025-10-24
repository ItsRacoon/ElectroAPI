import sqlite3
import os

# Get the database path
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'product_data.db')
SCHEMA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'schema.sql')

# Read the schema file
with open(SCHEMA_PATH, 'r') as f:
    schema_sql = f.read()

# Create/connect to database and execute schema
conn = sqlite3.connect(DB_PATH)
conn.executescript(schema_sql)
conn.commit()
conn.close()

print(f"Database initialized successfully at: {DB_PATH}")
print("Tables created: brands, products")