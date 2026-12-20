from flask import Blueprint, jsonify, request
from sqlalchemy import text
from werkzeug.security import generate_password_hash
from models import User, db

api_bp = Blueprint("api", __name__)

SAMPLE_PRODUCTS = [
    {"id": 1, "name": "Studio Condenser Mic", "price": 149.00},
    {"id": 2, "name": "USB Audio Interface", "price": 129.50},
    {"id": 3, "name": "USB-C Hub Dock", "price": 59.00},
]


@api_bp.route("/health/db")
def health_db():
    try:
        db.session.execute(text("SELECT 1"))
        return jsonify({"status": "ok", "database": "connected"}), 200
    except Exception as e:
        return jsonify({"status": "error", "detail": str(e)}), 500


@api_bp.route("/products")
def get_products():
    return jsonify(SAMPLE_PRODUCTS), 200


@api_bp.route("/products/<int:product_id>")
def get_product(product_id):
    product = next((p for p in SAMPLE_PRODUCTS if p["id"] == product_id), None)
    if not product:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(product), 200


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


@api_bp.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user.to_dict()), 200
