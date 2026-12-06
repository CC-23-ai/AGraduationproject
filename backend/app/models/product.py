from app import db


class Product(db.Model):
    __tablename__ = "products"

    id           = db.Column(db.Integer, primary_key=True)
    product_code = db.Column(db.String(64), unique=True, nullable=False)
    name         = db.Column(db.String(128), nullable=False)
    category     = db.Column(db.String(64))
    price        = db.Column(db.Numeric(10, 2), nullable=False)
    image        = db.Column(db.String(256))
    status       = db.Column(db.String(16), default="active")  # active / inactive

    def to_dict(self):
        return {
            "id": self.id,
            "product_code": self.product_code,
            "name": self.name,
            "category": self.category,
            "price": float(self.price),
            "image": self.image,
            "status": self.status,
        }
