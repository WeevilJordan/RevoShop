from decimal import Decimal, InvalidOperation
from flask import Blueprint, jsonify, request
from sqlalchemy import text
from werkzeug.security import check_password_hash, generate_password_hash
from models import Category, Order, Product, User, db, order_items

api_bp = Blueprint("api", __name__)

INACTIVE_ORDER_STATUSES = {"cancelled", "delivered", "completed"}


def _parse_decimal(value, field_name):
    try:
        dec = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return None, f"{field_name} must be a valid number"
    if dec.is_nan() or dec.is_infinite():
        return None, f"{field_name} must be a finite number"
    return dec, None


def _parse_int(value, field_name):
    if isinstance(value, bool):
        return None, f"{field_name} must be an integer"
    try:
        num = int(value)
    except (TypeError, ValueError):
        return None, f"{field_name} must be an integer"
    return num, None


@api_bp.route("/health/db")
def health_db():
    try:
        db.session.execute(text("SELECT 1"))
        return jsonify({"status": "ok", "database": "connected"}), 200
    except Exception as e:
        return jsonify({"status": "error", "detail": str(e)}), 500


# --- Auth & Users ---


@api_bp.route("/users", methods=["POST"])
def register_user():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    name = (data.get("name") or username).strip()
    city = (data.get("city") or "").strip() or None

    if not username or not email or not password:
        return jsonify({"error": "username, email, and password are required"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already registered"}), 409

    try:
        user = User(
            name=name,
            username=username,
            email=email,
            city=city,
            password_hash=generate_password_hash(password, method="pbkdf2:sha256"),
            role="customer",
        )
        db.session.add(user)
        db.session.commit()
        return jsonify(user.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to register user", "detail": str(e)}), 500


@api_bp.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user.to_dict()), 200


@api_bp.route("/auth/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    if not password or (not email and not username):
        return jsonify({"error": "email (or username) and password are required"}), 400

    if email:
        user = User.query.filter_by(email=email).first()
    else:
        user = User.query.filter_by(username=username).first()

    if not user or not user.password_hash or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "Invalid credentials"}), 401

    return jsonify({"message": "Login successful", "user": user.to_dict()}), 200


# --- Products ---


@api_bp.route("/products", methods=["POST"])
def create_product():
    data = request.get_json(silent=True) or {}
    product_name = (data.get("product_name") or data.get("name") or "").strip()
    raw_category_id = data.get("category_id")
    raw_price = data.get("price")
    raw_stock = data.get("stock", 0)

    if not product_name:
        return jsonify({"error": "product_name is required"}), 400

    category_id, cat_err = _parse_int(raw_category_id, "category_id")
    if cat_err:
        return jsonify({"error": cat_err}), 400

    if not db.session.get(Category, category_id):
        return jsonify({"error": "Category not found"}), 404

    price, price_err = _parse_decimal(raw_price, "price")
    if price_err:
        return jsonify({"error": price_err}), 400
    if price < 0:
        return jsonify({"error": "price cannot be negative"}), 400

    stock, stock_err = _parse_int(raw_stock, "stock")
    if stock_err:
        return jsonify({"error": stock_err}), 400
    if stock < 0:
        return jsonify({"error": "stock cannot be negative"}), 400

    try:
        product = Product(
            product_name=product_name,
            category_id=category_id,
            price=price.quantize(Decimal("0.01")),
            stock=stock,
        )
        db.session.add(product)
        db.session.commit()
        return jsonify(product.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to create product", "detail": str(e)}), 500


@api_bp.route("/products", methods=["GET"])
def get_products():
    products = Product.query.order_by(Product.id).all()
    return jsonify([p.to_dict() for p in products]), 200


@api_bp.route("/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    product = db.session.get(Product, product_id)
    if not product:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(product.to_dict()), 200


@api_bp.route("/products/<int:product_id>", methods=["PUT"])
def update_product(product_id):
    product = db.session.get(Product, product_id)
    if not product:
        return jsonify({"error": "Product not found"}), 404

    data = request.get_json(silent=True) or {}
    if not data:
        return jsonify({"error": "Request body is required"}), 400

    if "product_name" in data or "name" in data:
        new_name = (data.get("product_name") if "product_name" in data else data.get("name") or "").strip()
        if not new_name:
            return jsonify({"error": "product_name cannot be empty"}), 400
        product.product_name = new_name

    if "category_id" in data:
        category_id, cat_err = _parse_int(data.get("category_id"), "category_id")
        if cat_err:
            return jsonify({"error": cat_err}), 400
        if not db.session.get(Category, category_id):
            return jsonify({"error": "Category not found"}), 404
        product.category_id = category_id

    if "price" in data:
        price, price_err = _parse_decimal(data.get("price"), "price")
        if price_err:
            return jsonify({"error": price_err}), 400
        if price < 0:
            return jsonify({"error": "price cannot be negative"}), 400
        product.price = price.quantize(Decimal("0.01"))

    if "stock" in data:
        stock, stock_err = _parse_int(data.get("stock"), "stock")
        if stock_err:
            return jsonify({"error": stock_err}), 400
        if stock < 0:
            return jsonify({"error": "stock cannot be negative"}), 400
        product.stock = stock

    try:
        db.session.commit()
        return jsonify(product.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to update product", "detail": str(e)}), 500


@api_bp.route("/products/<int:product_id>", methods=["DELETE"])
def delete_product(product_id):
    product = db.session.get(Product, product_id)
    if not product:
        return jsonify({"error": "Product not found"}), 404

    active_order_exists = (
        db.session.execute(
            db.select(Order.id)
            .join(order_items, Order.id == order_items.c.order_id)
            .where(
                order_items.c.product_id == product_id,
                Order.status.notin_(INACTIVE_ORDER_STATUSES),
            )
            .limit(1)
        ).first()
        is not None
    )

    if active_order_exists:
        return (
            jsonify({"error": "Cannot delete product because it is linked to active orders"}),
            409,
        )

    try:
        db.session.delete(product)
        db.session.commit()
        return jsonify({"message": "Product deleted"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to delete product", "detail": str(e)}), 500


# --- Categories ---


@api_bp.route("/categories", methods=["POST"])
def create_category():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    description = data.get("description")
    if isinstance(description, str):
        description = description.strip() or None

    if not name:
        return jsonify({"error": "name is required"}), 400

    try:
        category = Category(name=name, description=description)
        db.session.add(category)
        db.session.commit()
        return jsonify(category.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to create category", "detail": str(e)}), 500


@api_bp.route("/categories", methods=["GET"])
def get_categories():
    categories = Category.query.order_by(Category.id).all()
    return jsonify([c.to_dict() for c in categories]), 200


@api_bp.route("/categories/<int:category_id>", methods=["GET"])
def get_category(category_id):
    category = db.session.get(Category, category_id)
    if not category:
        return jsonify({"error": "Category not found"}), 404
    return jsonify(category.to_dict(include_products=True)), 200


@api_bp.route("/categories/<int:category_id>", methods=["PUT"])
def update_category(category_id):
    category = db.session.get(Category, category_id)
    if not category:
        return jsonify({"error": "Category not found"}), 404

    data = request.get_json(silent=True) or {}
    if not data:
        return jsonify({"error": "Request body is required"}), 400

    if "name" in data:
        new_name = (data.get("name") or "").strip()
        if not new_name:
            return jsonify({"error": "name cannot be empty"}), 400
        category.name = new_name

    if "description" in data:
        desc = data.get("description")
        category.description = desc.strip() if isinstance(desc, str) and desc.strip() else None

    try:
        db.session.commit()
        return jsonify(category.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to update category", "detail": str(e)}), 500


@api_bp.route("/categories/<int:category_id>", methods=["DELETE"])
def delete_category(category_id):
    category = db.session.get(Category, category_id)
    if not category:
        return jsonify({"error": "Category not found"}), 404

    if category.products:
        return (
            jsonify({"error": "Cannot delete category while products are assigned to it"}),
            409,
        )

    try:
        db.session.delete(category)
        db.session.commit()
        return jsonify({"message": "Category deleted"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to delete category", "detail": str(e)}), 500


# --- Orders ---


@api_bp.route("/orders", methods=["POST"])
def create_order():
    data = request.get_json(silent=True) or {}
    user_id, user_err = _parse_int(data.get("user_id"), "user_id")
    if user_err:
        return jsonify({"error": user_err}), 400

    if not db.session.get(User, user_id):
        return jsonify({"error": "User not found"}), 404

    items = data.get("items")
    if not isinstance(items, list) or len(items) == 0:
        return jsonify({"error": "items must be a non-empty list"}), 400

    status = (data.get("status") or "pending").strip().lower()
    if not status:
        return jsonify({"error": "status cannot be empty"}), 400

    parsed_items = []
    total_price = Decimal("0.00")

    for entry in items:
        if not isinstance(entry, dict):
            return jsonify({"error": "Each item must be an object with product_id and quantity"}), 400

        product_id, prod_err = _parse_int(entry.get("product_id"), "product_id")
        if prod_err:
            return jsonify({"error": prod_err}), 400

        quantity, qty_err = _parse_int(entry.get("quantity", 1), "quantity")
        if qty_err:
            return jsonify({"error": qty_err}), 400
        if quantity <= 0:
            return jsonify({"error": "quantity must be greater than 0"}), 400

        product = db.session.get(Product, product_id)
        if not product:
            return jsonify({"error": f"Product {product_id} not found"}), 404

        if product.stock < quantity:
            return jsonify({"error": f"Insufficient stock for product {product_id}"}), 400

        unit_price = Decimal(str(product.price)).quantize(Decimal("0.01"))
        line_total = (unit_price * quantity).quantize(Decimal("0.01"))
        total_price += line_total
        parsed_items.append((product, quantity, unit_price))

    try:
        order = Order(
            user_id=user_id,
            status=status,
            total_price=total_price.quantize(Decimal("0.01")),
        )
        db.session.add(order)
        db.session.flush()

        for product, quantity, unit_price in parsed_items:
            product.stock -= quantity
            db.session.execute(
                order_items.insert().values(
                    order_id=order.id,
                    product_id=product.id,
                    quantity=quantity,
                    unit_price=unit_price,
                )
            )

        db.session.commit()
        return jsonify(order.to_dict(include_items=True)), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to create order", "detail": str(e)}), 500


@api_bp.route("/orders", methods=["GET"])
def get_orders():
    raw_user_id = request.args.get("user_id")
    if raw_user_id is None:
        body = request.get_json(silent=True) or {}
        raw_user_id = body.get("user_id")

    query = Order.query
    if raw_user_id is not None:
        user_id, user_err = _parse_int(raw_user_id, "user_id")
        if user_err:
            return jsonify({"error": user_err}), 400
        query = query.filter_by(user_id=user_id)

    orders = query.order_by(Order.id).all()
    return jsonify([o.to_dict(include_items=True) for o in orders]), 200


@api_bp.route("/orders/<int:order_id>", methods=["GET"])
def get_order(order_id):
    order = db.session.get(Order, order_id)
    if not order:
        return jsonify({"error": "Order not found"}), 404
    return jsonify(order.to_dict(include_items=True)), 200


@api_bp.route("/orders/<int:order_id>", methods=["PUT"])
def update_order(order_id):
    order = db.session.get(Order, order_id)
    if not order:
        return jsonify({"error": "Order not found"}), 404

    data = request.get_json(silent=True) or {}
    if not data:
        return jsonify({"error": "Request body is required"}), 400

    if "status" in data:
        new_status = (data.get("status") or "").strip().lower()
        if not new_status:
            return jsonify({"error": "status cannot be empty"}), 400
        order.status = new_status

    if "total_price" in data:
        total_price, price_err = _parse_decimal(data.get("total_price"), "total_price")
        if price_err:
            return jsonify({"error": price_err}), 400
        if total_price < 0:
            return jsonify({"error": "total_price cannot be negative"}), 400
        order.total_price = total_price.quantize(Decimal("0.01"))

    try:
        db.session.commit()
        return jsonify(order.to_dict(include_items=True)), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to update order", "detail": str(e)}), 500


@api_bp.route("/orders/<int:order_id>", methods=["DELETE"])
def delete_order(order_id):
    order = db.session.get(Order, order_id)
    if not order:
        return jsonify({"error": "Order not found"}), 404

    try:
        db.session.execute(order_items.delete().where(order_items.c.order_id == order.id))
        db.session.execute(db.delete(Order).where(Order.id == order.id))
        db.session.commit()
        return jsonify({"message": "Order deleted"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to delete order", "detail": str(e)}), 500

