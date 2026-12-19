-- 1. View all products that currently have stock available
SELECT id, product_name, price, stock
FROM products
WHERE stock > 0
ORDER BY price DESC;

-- 2. Top 3 highest-priced products
SELECT product_name, price
FROM products
ORDER BY price DESC
LIMIT 3;

-- 3. Find all orders for a specific user (e.g., user_id = 1)
SELECT id, ordered_at, status, total_price
FROM orders
WHERE user_id = 1
ORDER BY ordered_at DESC;

-- 4. Join products with categories to show each item's category name
SELECT p.id, p.product_name, c.name AS category_name, p.price, p.stock
FROM products p
JOIN categories c ON p.category_id = c.id
ORDER BY p.id;

-- 5. Join orders, users, order_items, and products for an order receipt view
SELECT
    o.id AS order_id,
    u.name AS customer_name,
    p.product_name,
    oi.quantity,
    oi.unit_price,
    (oi.quantity * oi.unit_price) AS line_total,
    o.status
FROM order_items oi
JOIN orders o ON oi.order_id = o.id
JOIN users u ON o.user_id = u.id
JOIN products p ON oi.product_id = p.id
ORDER BY o.id, oi.id;
