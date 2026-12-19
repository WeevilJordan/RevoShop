INSERT INTO users (name, email, city) VALUES
    ('Raka Pratama', 'raka.pratama@example.com', 'Jakarta'),
    ('Nadia Kusuma', 'nadia.kusuma@example.com', 'Bandung'),
    ('Bima Santoso', 'bima.santoso@example.com', 'Surabaya');

INSERT INTO categories (name, description) VALUES
    ('Audio & Gear', 'Headphones, microphones, speakers, and studio accessories'),
    ('Desk & Workspace', 'Monitors, cables, stands, and desk setup essentials'),
    ('Apparel & Footwear', 'Everyday clothing, hoodies, and casual shoes');

INSERT INTO products (category_id, product_name, price, stock) VALUES
    (1, 'Studio Condenser Mic', 149.00, 15),
    (1, 'USB Audio Interface', 129.50, 20),
    (2, 'USB-C Hub Dock', 59.00, 35),
    (2, 'DisplayPort Cable 2m', 18.00, 0),
    (3, 'Heavyweight Graphic Hoodie', 64.00, 25);

INSERT INTO orders (user_id, status, total_price) VALUES
    (1, 'delivered', 278.50),
    (2, 'pending', 59.00),
    (1, 'shipped', 64.00);

INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
    (1, 1, 1, 149.00),
    (1, 2, 1, 129.50),
    (2, 3, 1, 59.00),
    (3, 5, 1, 64.00);
