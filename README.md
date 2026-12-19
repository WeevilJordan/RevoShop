# RevoShop — Assignment 1: PostgreSQL Database Design

## Overview
Relational database design for **RevoShop** using PostgreSQL (`revoshop_db`), consisting of five core tables: `users`, `categories`, `products`, `orders`, and `order_items`.

## Tables & Relationships
- **users**: Stores customer profiles (`id`, `name`, `email`, `city`, `created_at`).
- **categories**: Stores product categories (`id`, `name`, `description`).
- **products**: Stores catalog items (`id`, `category_id`, `product_name`, `price`, `stock`, `created_at`), linked to `categories`.
- **orders**: Stores customer orders (`id`, `user_id`, `ordered_at`, `status`, `total_price`), linked to `users`.
- **order_items**: Junction/line-item table (`id`, `order_id`, `product_id`, `quantity`, `unit_price`) linking `orders` and `products`.

## Entity-Relationship Diagram (ERD)
![RevoShop ERD](docs/erd.png)

## How to Run
1. Create `revoshop_db` in pgAdmin or via terminal:
   `createdb -U postgres revoshop_db`
2. Run `schema.sql` against `revoshop_db`:
   `psql -U postgres -d revoshop_db -f schema.sql`
3. Run `seed.sql` to insert sample data:
   `psql -U postgres -d revoshop_db -f seed.sql`
4. Run `queries.sql` to verify data and relationships:
   `psql -U postgres -d revoshop_db -f queries.sql`