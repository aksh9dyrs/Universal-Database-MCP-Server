-- PostgreSQL Sample Data Initialization
-- This script creates sample tables and data for testing the Universal DB MCP Server

-- Create users table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    age INTEGER,
    active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create products table
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    price DECIMAL(10,2) NOT NULL,
    category VARCHAR(50),
    in_stock BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create orders table
CREATE TABLE IF NOT EXISTS orders (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    product_id INTEGER REFERENCES products(id),
    quantity INTEGER NOT NULL DEFAULT 1,
    total_amount DECIMAL(10,2),
    order_status VARCHAR(20) DEFAULT 'pending',
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert sample users
INSERT INTO users (name, email, age, active) VALUES
    ('John Doe', 'john.doe@example.com', 30, true),
    ('Jane Smith', 'jane.smith@example.com', 25, true),
    ('Bob Johnson', 'bob.johnson@example.com', 35, false),
    ('Alice Brown', 'alice.brown@example.com', 28, true),
    ('Charlie Wilson', 'charlie.wilson@example.com', 42, true)
ON CONFLICT (email) DO NOTHING;

-- Insert sample products
INSERT INTO products (name, description, price, category, in_stock) VALUES
    ('Laptop Pro', 'High-performance laptop for professionals', 1299.99, 'Electronics', true),
    ('Wireless Mouse', 'Ergonomic wireless mouse with long battery life', 29.99, 'Electronics', true),
    ('Office Chair', 'Comfortable ergonomic office chair', 199.50, 'Furniture', true),
    ('Coffee Mug', 'Ceramic coffee mug with company logo', 12.99, 'Accessories', true),
    ('Notebook Set', 'Set of 3 professional notebooks', 15.99, 'Stationery', false)
ON CONFLICT DO NOTHING;

-- Insert sample orders
INSERT INTO orders (user_id, product_id, quantity, total_amount, order_status) VALUES
    (1, 1, 1, 1299.99, 'completed'),
    (1, 2, 2, 59.98, 'completed'),
    (2, 3, 1, 199.50, 'pending'),
    (3, 4, 3, 38.97, 'shipped'),
    (4, 2, 1, 29.99, 'completed'),
    (5, 5, 2, 31.98, 'cancelled')
ON CONFLICT DO NOTHING;

-- Create some views for testing
CREATE OR REPLACE VIEW active_users AS
SELECT id, name, email, age
FROM users 
WHERE active = true;

CREATE OR REPLACE VIEW order_summary AS
SELECT 
    o.id,
    u.name as customer_name,
    p.name as product_name,
    o.quantity,
    o.total_amount,
    o.order_status,
    o.order_date
FROM orders o
JOIN users u ON o.user_id = u.id
JOIN products p ON o.product_id = p.id;

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_active ON users(active);
CREATE INDEX IF NOT EXISTS idx_products_category ON products(category);
CREATE INDEX IF NOT EXISTS idx_orders_user_id ON orders(user_id);
CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(order_status);

-- Grant permissions
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO testuser;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO testuser;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO testuser;