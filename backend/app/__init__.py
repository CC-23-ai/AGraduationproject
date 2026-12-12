from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
limiter = Limiter(key_func=get_remote_address, default_limits=[])


def create_app():
    app = Flask(__name__)
    app.config.from_object("app.config.Config")

    # JWT 配置
    app.config["JWT_SECRET_KEY"] = app.config.get("JWT_SECRET_KEY", "jwt-dev-secret")

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    limiter.init_app(app)
    CORS(app)

    from app.routes.auth     import bp as auth_bp
    from app.routes.products import bp as products_bp
    from app.routes.sessions import bp as sessions_bp
    from app.routes.carts    import bp as carts_bp
    from app.routes.orders   import bp as orders_bp
    from app.routes.vision   import bp as vision_bp

    app.register_blueprint(auth_bp,     url_prefix="/api/auth")
    app.register_blueprint(products_bp, url_prefix="/api/products")
    app.register_blueprint(sessions_bp, url_prefix="/api/sessions")
    app.register_blueprint(carts_bp,    url_prefix="/api/cart")
    app.register_blueprint(orders_bp,   url_prefix="/api/orders")
    app.register_blueprint(vision_bp,   url_prefix="/api/vision")

    # 初始化管理员账号（表为空时）
    with app.app_context():
        from app.models.user import User
        from app.models import product as _product
        from app.models import session as _session
        from app.models import event as _event
        from app.models import cart as _cart
        from app.models import order as _order
        from app.models.identity_binding import IdentityBinding
        from app.models.identity_presence import IdentityPresence
        from app.models.camera_status import CameraStatus
        db.create_all()
        if User.query.filter_by(role="admin").count() == 0:
            admin = User(username="admin", role="admin")
            admin.set_password("admin123")
            db.session.add(admin)
            db.session.commit()

    return app
