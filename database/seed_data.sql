-- Simulated E-Commerce QA Seed Data (MySQL 8.0+)
USE ecommerce_qa;

INSERT INTO users (id, full_name, email, password_hash, country, city) VALUES
    (1, 'Aarav Sharma', 'aarav.sharma@example.test', 'sha256$demo_hash_1', 'India', 'Bengaluru'),
    (2, 'Maya Patel', 'maya.patel@example.test', 'sha256$demo_hash_2', 'India', 'Mumbai'),
    (3, 'Liam Carter', 'liam.carter@example.test', 'sha256$demo_hash_3', 'United States', 'Austin'),
    (4, 'Sofia Brooks', 'sofia.brooks@example.test', 'sha256$demo_hash_4', 'United Kingdom', 'London');

INSERT INTO categories (id, name, parent_group) VALUES
    (1, 'Dress', 'Women'),
    (2, 'Tops', 'Women'),
    (3, 'Tshirts', 'Men'),
    (4, 'Jeans', 'Men'),
    (5, 'Kids Dress', 'Kids');

INSERT INTO products (id, sku, name, brand, category_id, price, stock_qty, is_active) VALUES
    (1, 'SKU-TOP-001', 'Blue Top', 'Polo', 2, 500.00, 30, TRUE),
    (2, 'SKU-TSH-001', 'Men Tshirt', 'H&M', 3, 400.00, 50, TRUE),
    (3, 'SKU-DRS-001', 'Sleeveless Dress', 'Madame', 1, 1000.00, 18, TRUE),
    (4, 'SKU-DRS-002', 'Stylish Dress', 'Madame', 1, 1500.00, 12, TRUE),
    (5, 'SKU-TOP-002', 'Winter Top', 'Mast & Harbour', 2, 600.00, 25, TRUE),
    (6, 'SKU-JNS-001', 'Soft Stretch Jeans', 'Polo', 4, 799.00, 22, TRUE),
    (7, 'SKU-KDS-001', 'Frozen Tops For Kids', 'Allen Solly Junior', 5, 278.00, 40, TRUE),
    (8, 'SKU-TSH-002', 'Pure Cotton V-Neck T-Shirt', 'H&M', 3, 1299.00, 15, TRUE);

INSERT INTO cart_items (user_id, product_id, quantity) VALUES
    (2, 1, 2),
    (2, 5, 1),
    (3, 6, 1);

INSERT INTO orders (id, order_number, user_id, status, total_amount) VALUES
    (1, 'ORD-2026-1001', 1, 'DELIVERED', 1400.00),
    (2, 'ORD-2026-1002', 2, 'PAID', 1500.00),
    (3, 'ORD-2026-1003', 3, 'SHIPPED', 1598.00),
    (4, 'ORD-2026-1004', 1, 'CANCELLED', 600.00);

INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
    (1, 1, 2, 500.00),
    (1, 2, 1, 400.00),
    (2, 4, 1, 1500.00),
    (3, 6, 2, 799.00),
    (4, 5, 1, 600.00);

INSERT INTO payments (order_id, payment_method, payment_status, amount_paid, transaction_ref) VALUES
    (1, 'CARD', 'SUCCESS', 1400.00, 'TXN-QA-1001'),
    (2, 'UPI', 'SUCCESS', 1500.00, 'TXN-QA-1002'),
    (3, 'NETBANKING', 'SUCCESS', 1598.00, 'TXN-QA-1003'),
    (4, 'CARD', 'REFUNDED', 600.00, 'TXN-QA-1004');
