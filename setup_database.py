"""
Setup script to create a sample SQLite database for the Text-to-SQL demo.
This creates a simple e-commerce database with products, customers, and orders.
"""

import sqlite3
import os

DATABASE_PATH = "demo_ecommerce.db"

# DDL statements that will be embedded for SQL generation
DDL_STATEMENTS = """
-- Products table stores all product information
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    stock_quantity INTEGER DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Customers table stores customer information
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    city TEXT,
    country TEXT DEFAULT 'USA',
    joined_date DATE DEFAULT CURRENT_DATE
);

-- Orders table tracks all customer orders
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    order_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    total_amount DECIMAL(10, 2),
    status TEXT DEFAULT 'pending',
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- Order items links products to orders
CREATE TABLE order_items (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);
"""

# Sample data
SAMPLE_DATA = """
-- Insert sample products
INSERT INTO products (name, category, price, stock_quantity) VALUES
    ('MacBook Pro 16"', 'Electronics', 2499.99, 50),
    ('iPhone 15 Pro', 'Electronics', 1199.99, 150),
    ('AirPods Pro', 'Electronics', 249.99, 300),
    ('iPad Air', 'Electronics', 599.99, 100),
    ('Apple Watch Series 9', 'Electronics', 399.99, 200),
    ('Sony WH-1000XM5', 'Electronics', 349.99, 75),
    ('Samsung Galaxy S24', 'Electronics', 999.99, 120),
    ('Dell XPS 15', 'Electronics', 1899.99, 40),
    ('Organic Cotton T-Shirt', 'Clothing', 29.99, 500),
    ('Levi 501 Jeans', 'Clothing', 79.99, 200),
    ('Nike Air Max', 'Footwear', 159.99, 150),
    ('Adidas Ultraboost', 'Footwear', 189.99, 100),
    ('The Art of Programming', 'Books', 49.99, 80),
    ('Clean Code', 'Books', 39.99, 120),
    ('Coffee Maker Pro', 'Home', 129.99, 60);

-- Insert sample customers
INSERT INTO customers (name, email, city, country) VALUES
    ('John Smith', 'john.smith@email.com', 'New York', 'USA'),
    ('Sarah Johnson', 'sarah.j@email.com', 'Los Angeles', 'USA'),
    ('Michael Chen', 'mchen@email.com', 'San Francisco', 'USA'),
    ('Emily Davis', 'emily.d@email.com', 'Chicago', 'USA'),
    ('Robert Wilson', 'rwilson@email.com', 'Houston', 'USA'),
    ('Jessica Brown', 'jbrown@email.com', 'Phoenix', 'USA'),
    ('David Lee', 'dlee@email.com', 'Seattle', 'USA'),
    ('Amanda Martinez', 'amartinez@email.com', 'Miami', 'USA'),
    ('James Taylor', 'jtaylor@email.com', 'Boston', 'USA'),
    ('Lisa Anderson', 'landerson@email.com', 'Denver', 'USA');

-- Insert sample orders
INSERT INTO orders (customer_id, order_date, total_amount, status) VALUES
    (1, '2024-01-15 10:30:00', 2749.98, 'completed'),
    (2, '2024-01-16 14:20:00', 1449.98, 'completed'),
    (3, '2024-01-17 09:45:00', 399.99, 'completed'),
    (1, '2024-01-18 16:00:00', 249.99, 'shipped'),
    (4, '2024-01-19 11:30:00', 599.99, 'completed'),
    (5, '2024-01-20 13:15:00', 1899.99, 'shipped'),
    (6, '2024-01-21 10:00:00', 189.99, 'pending'),
    (7, '2024-01-22 15:45:00', 2499.99, 'completed'),
    (2, '2024-01-23 12:30:00', 349.99, 'shipped'),
    (8, '2024-01-24 09:00:00', 1199.99, 'pending'),
    (3, '2024-01-25 14:00:00', 79.99, 'completed'),
    (9, '2024-01-26 11:20:00', 89.98, 'completed'),
    (10, '2024-01-27 16:30:00', 159.99, 'shipped');

-- Insert order items
INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
    (1, 1, 1, 2499.99),
    (1, 3, 1, 249.99),
    (2, 2, 1, 1199.99),
    (2, 3, 1, 249.99),
    (3, 5, 1, 399.99),
    (4, 3, 1, 249.99),
    (5, 4, 1, 599.99),
    (6, 8, 1, 1899.99),
    (7, 12, 1, 189.99),
    (8, 1, 1, 2499.99),
    (9, 6, 1, 349.99),
    (10, 2, 1, 1199.99),
    (11, 10, 1, 79.99),
    (12, 13, 1, 49.99),
    (12, 14, 1, 39.99),
    (13, 11, 1, 159.99);
"""


def setup_database():
    """Create and populate the demo database."""
    # Remove existing database
    if os.path.exists(DATABASE_PATH):
        os.remove(DATABASE_PATH)
        print(f"Removed existing database: {DATABASE_PATH}")

    # Create new database
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    # Execute DDL
    cursor.executescript(DDL_STATEMENTS)
    print("✓ Created database schema")

    # Insert sample data
    cursor.executescript(SAMPLE_DATA)
    print("✓ Inserted sample data")

    conn.commit()
    conn.close()
    print(f"\n✅ Database created successfully: {DATABASE_PATH}")

    return DDL_STATEMENTS


def get_ddl():
    """Return DDL statements for embedding."""
    return DDL_STATEMENTS


if __name__ == "__main__":
    setup_database()


