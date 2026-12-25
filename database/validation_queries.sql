-- Standalone SQL Validation Queries for E-Commerce QA Portfolio

-- 1. Check for duplicate user emails
SELECT email, COUNT(*) AS occurrence_count
FROM users
GROUP BY email
HAVING COUNT(*) > 1;

-- 2. Detect missing / invalid product prices or negative inventory
SELECT id, sku, name, price, stock_qty
FROM products
WHERE price <= 0 OR stock_qty < 0 OR name IS NULL OR TRIM(name) = '';

-- 3. Reconcile order totals against sum of order_items
SELECT o.id, o.order_number, o.total_amount,
       COALESCE(SUM(oi.quantity * oi.unit_price), 0) AS computed_total
FROM orders o
LEFT JOIN order_items oi ON o.id = oi.order_id
GROUP BY o.id, o.order_number, o.total_amount
HAVING ABS(o.total_amount - COALESCE(SUM(oi.quantity * oi.unit_price), 0)) > 0.01;

-- 4. Order history report per customer (JOIN + GROUP BY)
SELECT u.full_name, u.email, COUNT(o.id) AS total_orders,
       COALESCE(SUM(CASE WHEN o.status <> 'CANCELLED' THEN o.total_amount ELSE 0 END), 0) AS net_spend
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
GROUP BY u.id, u.full_name, u.email
ORDER BY net_spend DESC;

-- 5. Verify cancelled orders are refunded
SELECT o.order_number, o.status, p.payment_status, p.amount_paid
FROM orders o
INNER JOIN payments p ON o.id = p.order_id
WHERE o.status = 'CANCELLED' AND p.payment_status <> 'REFUNDED';
