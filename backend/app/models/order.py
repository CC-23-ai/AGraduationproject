from datetime import datetime
from app import db


class Order(db.Model):
    __tablename__ = "orders"

    id           = db.Column(db.Integer, primary_key=True)
    order_no     = db.Column(db.String(64), unique=True, nullable=False)
    session_id   = db.Column(db.Integer, db.ForeignKey("customer_sessions.id"))
    total_amount = db.Column(db.Numeric(10, 2), nullable=False)
    order_status = db.Column(db.String(16), default="pending")
    # pending / paying / paid / failed / closed
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)

    items = db.relationship("OrderItem", backref="order", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "order_no": self.order_no,
            "session_id": self.session_id,
            "total_amount": float(self.total_amount),
            "order_status": self.order_status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "items": [i.to_dict() for i in self.items],
        }


class OrderItem(db.Model):
    __tablename__ = "order_items"

    id           = db.Column(db.Integer, primary_key=True)
    order_id     = db.Column(db.Integer, db.ForeignKey("orders.id"))
    product_id   = db.Column(db.Integer, db.ForeignKey("products.id"))
    product_name = db.Column(db.String(128))   # 快照，不受价格变动影响
    quantity     = db.Column(db.Integer)
    unit_price   = db.Column(db.Numeric(10, 2))
    subtotal     = db.Column(db.Numeric(10, 2))

    def to_dict(self):
        return {
            "product_id": self.product_id,
            "product_name": self.product_name,
            "quantity": self.quantity,
            "unit_price": float(self.unit_price),
            "subtotal": float(self.subtotal),
        }
