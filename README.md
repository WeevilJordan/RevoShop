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
1. Create the database `revoshop_db` in PostgreSQL / pgAdmin.
2. Run `schema.sql` to create all tables and constraints.
3. Run `seed.sql` to insert sample data.
4. Run queries from `queries.sql` to verify data and relationships.
