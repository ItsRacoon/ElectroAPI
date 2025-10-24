import sqlite3
import os
import requests

# Get the database path
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'product_data.db')

# API URLs
ELECTRONICS_API_URL = 'http://interview.surya-digital.in/get-electronics'
BRANDS_API_URL = 'http://interview.surya-digital.in/get-electronics-brands'

print("Fetching data from external APIs...")

# Fetch data from APIs
products_response = requests.get(ELECTRONICS_API_URL)
brands_response = requests.get(BRANDS_API_URL)

products_data = products_response.json()
brands_data = brands_response.json()

print(f"Fetched {len(products_data)} products and {len(brands_data)} brands")

# Connect to database
conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")
cursor = conn.cursor()

# Insert brands first
print("\nInserting brands...")
brand_id_map = {}  # Map brand name to brand_id

for brand in brands_data:
    brand_name = brand.get('brandName')
    if not brand_name:
        continue
    
    address = brand.get('address', {})
    
    cursor.execute('''
        INSERT OR IGNORE INTO brands (name, year_founded, street, city, state, postal_code, country)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (
        brand_name,
        brand.get('yearFounded'),
        address.get('street'),
        address.get('city'),
        address.get('state'),
        address.get('postalCode'),
        address.get('country')
    ))
    
    # Get the brand_id (either newly inserted or existing)
    cursor.execute('SELECT brand_id FROM brands WHERE name = ?', (brand_name,))
    brand_id_map[brand_name] = cursor.fetchone()[0]

print(f"Inserted {len(brand_id_map)} brands")

# Insert products
print("\nInserting products...")
products_inserted = 0

for product in products_data:
    brand_name = product.get('brandName')
    
    # Get or create brand_id
    if brand_name not in brand_id_map:
        # Brand not in brands API, create it
        cursor.execute('''
            INSERT OR IGNORE INTO brands (name)
            VALUES (?)
        ''', (brand_name,))
        conn.commit()  # Commit before selecting
        cursor.execute('SELECT brand_id FROM brands WHERE name = ?', (brand_name,))
        result = cursor.fetchone()
        if result:
            brand_id_map[brand_name] = result[0]
        else:
            print(f"Warning: Could not find brand_id for {brand_name}")
            continue
    
    brand_id = brand_id_map[brand_name]
    
    cursor.execute('''
        INSERT INTO products (
            brand_id, product_name, category_name, description_text,
            price, currency, processor, memory, release_date,
            average_rating, rating_count
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        brand_id,
        product.get('productName'),
        product.get('category'),
        product.get('description'),
        product.get('price'),
        product.get('currency'),
        product.get('processor'),
        product.get('memory'),
        product.get('releaseDate'),
        product.get('averageRating'),
        product.get('ratingCount')
    ))
    products_inserted += 1

conn.commit()
conn.close()

print(f"Inserted {products_inserted} products")
print("\nDatabase populated successfully!")