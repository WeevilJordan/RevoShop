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

## Checkpoint 2: Flask & SQLAlchemy Layer

### What Was Added & Refactored
- **Modular Project Structure**: Organized the application across `app.py`, `config.py`, `models.py`, and `routes.py`, with dependencies listed in `requirements.txt`.
- **SQLAlchemy Models & Many-to-Many Join**: Defined SQLAlchemy models for `User`, `Category`, `Product`, and `Order`, modeling `order_items` via `db.Table()` to support many-to-many relationships between orders and products.
- **User Authentication Fields & Server-Side Role**: Added `username`, `password_hash`, and `role` to `User`, hashing passwords with `pbkdf2:sha256` (for macOS Python 3.9 compatibility) and enforcing `role = "customer"` server-side during registration.
- **Database Migrations (`Flask-Migrate`)**: Initialized `migrations/` and applied migration `8aa8d4c83126` (`flask db upgrade`) to add the auth and `role` columns while preserving existing `users` records and legacy `name` and `city` columns.
- **API Endpoints**: Implemented product listing/detail routes (`GET /products`, `GET /products/<id>`) and user registration/retrieval routes (`POST /users`, `GET /users/<id>` with 404 handling for missing users).

### Setup & Verification Notes
- On a fresh database, run `schema.sql` and `seed.sql` on `revoshop_db` first, configure `DATABASE_URL` in `.env` (`postgresql://user:password@host/dbname`), and then run `flask db upgrade`.
- Start the server with `python3 app.py` and test endpoints in Postman, or inspect relationships via `flask shell` and pgAdmin.
