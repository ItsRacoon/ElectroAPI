-- Sample Brand Data
INSERT INTO brands (name, year_founded, street, city, state, postal_code, country) VALUES
('Quantum', 2010, '123 Innovation Drive', 'Sanjose', 'California', '95113', 'USA'),
('Stellar', 1995, '45 Tech Way', 'Boston', 'Massachusetts', '02110', 'USA'),
('Aura', 2022, '700 Main Street', 'Austin', 'Texas', '78701', 'USA');

-- Sample Product Data (Note: Dates are set for testing filters)

-- Quantum product, Release: 2025-02-15
INSERT INTO products (brand_id, product_name, category_name, description_text, price, currency, processor, memory, release_date, average_rating, rating_count)
VALUES (
    (SELECT brand_id FROM brands WHERE name = 'Quantum'), 
    'Quantum X-Laptop', 
    'Laptops', 
    'A powerful laptop for professionals.', 
    1599.99, 
    'USD', 
    'Core i9', 
    '32GB', 
    '2025-02-15', 
    4.8, 
    150
);

-- Stellar product, Release: 2024-11-20
INSERT INTO products (brand_id, product_name, category_name, description_text, price, currency, processor, memory, release_date, average_rating, rating_count)
VALUES (
    (SELECT brand_id FROM brands WHERE name = 'Stellar'), 
    'Stellar Monitor 4K', 
    'Monitors', 
    'Ultra-high definition display.', 
    699.50, 
    'USD', 
    NULL, 
    NULL, 
    '2024-11-20', 
    4.5, 
    300
);

-- Aura product, Release: 2025-03-20
INSERT INTO products (brand_id, product_name, category_name, description_text, price, currency, processor, memory, release_date, average_rating, rating_count)
VALUES (
    (SELECT brand_id FROM brands WHERE name = 'Aura'), 
    'Aura Pad Z', 
    'Tablets', 
    'Next-gen tablet with stylus support.', 
    899.00, 
    'USD', 
    'M1 Ultra', 
    '8GB', 
    '2025-03-20', 
    4.9, 
    50
);