from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS

db = SQLAlchemy()
migrate = Migrate()


def create_app():
    app = Flask(__name__)
    app.config.from_object("app.config.Config")

    db.init_app(app)
    migrate.init_app(app, db)
    CORS(app)

    from app.routes.products import bp as products_bp
    from app.routes.sessions import bp as sessions_bp
    from app.routes.carts    import bp as carts_bp
    from app.routes.orders   import bp as orders_bp
    from app.routes.vision   import bp as vision_bp

    app.register_blueprint(products_bp, url_prefix="/api/products")
    app.register_blueprint(sessions_bp, url_prefix="/api/sessions")
    app.register_blueprint(carts_bp,    url_prefix="/api/cart")
    app.register_blueprint(orders_bp,   url_prefix="/api/orders")
    app.register_blueprint(vision_bp,   url_prefix="/api/vision")

    return app
