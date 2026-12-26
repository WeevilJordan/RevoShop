from flask import Flask
from config import Config
from models import Category, Order, Product, User, db, migrate, order_items
from routes import api_bp


def create_app():
    flask_app = Flask(__name__)
    flask_app.config.from_object(Config)

    db.init_app(flask_app)
    migrate.init_app(flask_app, db)
    flask_app.register_blueprint(api_bp)

    return flask_app


app = create_app()

if __name__ == "__main__":
    app.run(debug=app.config.get("DEBUG", False), port=5000)
