import os
from dotenv import load_dotenv
from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text

load_dotenv()

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

SAMPLE_PRODUCTS = [
    {"id": 1, "name": "Studio Condenser Mic", "price": 149.00},
    {"id": 2, "name": "USB Audio Interface", "price": 129.50},
    {"id": 3, "name": "USB-C Hub Dock", "price": 59.00},
]


@app.route("/health/db")
def health_db():
    try:
        db.session.execute(text("SELECT 1"))
        return jsonify({"status": "ok", "database": "connected"}), 200
    except Exception as e:
        return jsonify({"status": "error", "detail": str(e)}), 500


@app.route("/products")
def get_products():
    return jsonify(SAMPLE_PRODUCTS), 200


@app.route("/products/<int:product_id>")
def get_product(product_id):
    product = next((p for p in SAMPLE_PRODUCTS if p["id"] == product_id), None)
    if not product:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(product), 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)
