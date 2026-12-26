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

## Checkpoint 3: RevoShop API — Complete (Local)

### Overview
RevoShop is a local e-commerce backend REST API built with Flask and PostgreSQL that manages users and authentication, product catalogs, categories, and customer orders with line-item tracking and stock updates.

### Features Implemented
- **Full CRUD Endpoints**:
  - **Users & Auth**: `POST /users`, `GET /users/<id>`, `POST /auth/login`
  - **Products**: `GET /products`, `GET /products/<id>`, `POST /products`, `PUT /products/<id>`, `DELETE /products/<id>`
  - **Categories**: `GET /categories`, `GET /categories/<id>`, `POST /categories`, `PUT /categories/<id>`, `DELETE /categories/<id>`
  - **Orders**: `GET /orders`, `GET /orders/<id>`, `POST /orders`, `PUT /orders/<id>`, `DELETE /orders/<id>`
- **Many-to-Many Order & Product Relationship**: Orders link to products through the `order_items` association table, recording `quantity` and `unit_price` per line item, calculating order totals, deducting product stock on order creation, and serializing models via `to_dict()`.
- **Input Validation & Error Handling**: Validates required fields, types, numeric/stock bounds, and missing IDs (`400`/`404` responses), and wraps database writes in `try`/`except` blocks with `db.session.rollback()` on failure.
- **Deletion Guards**: Blocks deleting a product (`409`) when active orders reference it in `order_items` (and blocks deleting a category that still has assigned products).
- **Environment & Secret Management**: Loads sensitive settings (`DATABASE_URL`, `SECRET_KEY`, `FLASK_DEBUG`) from `.env` via `python-dotenv` and `os.getenv()`, using `.env.example` as a safe template and ignoring `.env`, virtual environments, and caches via `.gitignore`.

### Technologies Used
- **Flask** & **Flask-Migrate**
- **SQLAlchemy**
- **PostgreSQL** & **pgAdmin**
- **pytest**
- **Locust**
- **python-dotenv**

### How to Run the Project Locally
1. **Clone the repository**:
   ```bash
   git clone <your-repository-url>
   cd RevoShop
   ```
2. **Create and activate a virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Configure environment variables**:
   Copy `.env.example` to `.env` and fill in your local PostgreSQL credentials and secret key:
   ```bash
   cp .env.example .env
   ```
5. **Prepare the PostgreSQL database and apply migrations**:
   Ensure `revoshop_db` exists (and `schema.sql` / `seed.sql` are applied if starting from scratch), then run:
   ```bash
   flask db upgrade
   ```
6. **Start the Flask API server**:
   ```bash
   flask run
   ```
   *(Or run `python3 app.py`.)*

### Running Tests & Load Tests
- **Category CRUD `pytest` suite** (happy paths and error cases):
  ```bash
  python3 -m pytest -v
  ```
- **Locust sequential user journey load test** (`GET /products` -> `GET /products/<id>` -> `POST /orders` -> `GET /orders/<id>`, ramped from 50 to 200 users via `http://localhost:8089`):
  ```bash
  locust -f locustfile.py --host=[http://127.0.0.1:5000](http://127.0.0.1:5000)
  ```
