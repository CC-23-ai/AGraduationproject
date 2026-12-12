from datetime import datetime
from app import db


class BehaviorEvent(db.Model):
    __tablename__ = "behavior_events"

    id                = db.Column(db.Integer, primary_key=True)
    session_id        = db.Column(db.Integer, db.ForeignKey("customer_sessions.id"))
    camera_id         = db.Column(db.String(32))
    track_id          = db.Column(db.String(32))
    visual_global_id  = db.Column(db.String(64))  # 视觉 ReID 全局号，如 User_001
    product_id        = db.Column(db.Integer, db.ForeignKey("products.id"))
    product_name      = db.Column(db.String(128))  # 视觉上报的商品名（YOLO 类别名）
    event_type   = db.Column(db.String(16))    # pickup / return
    confidence   = db.Column(db.Float)
    event_status = db.Column(db.String(16), default="pending")  # pending / confirmed / cancelled
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "session_id": self.session_id,
            "camera_id": self.camera_id,
            "track_id": self.track_id,
            "visual_global_id": self.visual_global_id,
            "product_id": self.product_id,
            "product_name": self.product_name,
            "event_type": self.event_type,
            "confidence": self.confidence,
            "event_status": self.event_status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
