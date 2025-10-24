-- PRAGMA is used to enforce foreign key constraints
PRAGMA foreign_keys = ON;

-- Brands Table
CREATE TABLE IF NOT EXISTS brands (
    brand_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    year_founded INTEGER,
    street TEXT,
    city TEXT,
    state TEXT,
    postal_code TEXT,
    country TEXT
);

-- Products Table
CREATE TABLE IF NOT EXISTS products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    brand_id INTEGER NOT NULL,
    product_name TEXT NOT NULL,
    category_name TEXT,
    description_text TEXT,
    price REAL, -- Use REAL for floating-point prices
    currency TEXT,
    processor TEXT,
    memory TEXT,
    release_date TEXT, -- Storing as ISO 8601 text 'YYYY-MM-DD'
    average_rating REAL,
    rating_count INTEGER,
    FOREIGN KEY (brand_id) REFERENCES brands (brand_id)
);