from datetime import datetime, timezone
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
migrate = Migrate()

order_items = db.Table(
    "order_items",
    db.Column("id", db.Integer, primary_key=True),
    db.Column("order_id", db.Integer, db.ForeignKey("orders.id"), nullable=False),
    db.Column("product_id", db.Integer, db.ForeignKey("products.id"), nullable=False),
    db.Column("quantity", db.Integer, nullable=False, default=1),
    db.Column("unit_price", db.Numeric(10, 2), nullable=False),
)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=True)
    username = db.Column(db.String(80), nullable=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    city = db.Column(db.String(100), nullable=True)
    password_hash = db.Column(db.String(255), nullable=True)
    role = db.Column(db.String(30), nullable=False, default="customer")
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    orders = db.relationship("Order", backref="user", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "username": self.username,
            "email": self.email,
            "city": self.city,
            "role": self.role,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=True)

    products = db.relationship("Product", backref="category", lazy=True)

    def to_dict(self, include_products=False):
        data = {
            "id": self.id,
            "name": self.name,
            "description": self.description,
        }
        if include_products:
            data["products"] = [p.to_dict() for p in self.products]
        return data


class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)
    product_name = db.Column(db.String(150), nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    stock = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    def to_dict(self):
        return {
            "id": self.id,
            "category_id": self.category_id,
            "product_name": self.product_name,
            "price": float(self.price) if self.price is not None else None,
            "stock": self.stock,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    ordered_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    status = db.Column(db.String(50), nullable=False, default="pending")
    total_price = db.Column(db.Numeric(10, 2), nullable=False, default=0)

    products = db.relationship(
        "Product",
        secondary=order_items,
        backref=db.backref("orders", lazy="dynamic"),
        lazy="subquery",
    )

    def to_dict(self, include_items=False):
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "ordered_at": self.ordered_at.isoformat() if self.ordered_at else None,
            "status": self.status,
            "total_price": float(self.total_price) if self.total_price is not None else None,
        }
        if include_items:
            rows = db.session.execute(
                db.select(
                    order_items.c.id,
                    order_items.c.product_id,
                    order_items.c.quantity,
                    order_items.c.unit_price,
                ).where(order_items.c.order_id == self.id)
            ).all()
            product_map = {p.id: p for p in self.products}
            items = []
            for row in rows:
                prod = product_map.get(row.product_id)
                items.append(
                    {
                        "id": row.id,
                        "product_id": row.product_id,
                        "product_name": prod.product_name if prod else None,
                        "quantity": row.quantity,
                        "unit_price": float(row.unit_price) if row.unit_price is not None else None,
                    }
                )
            data["items"] = items
            data["products"] = [p.to_dict() for p in self.products]
        return data
