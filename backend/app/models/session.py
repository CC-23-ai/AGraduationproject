from datetime import datetime
from app import db


class CustomerSession(db.Model):
    __tablename__ = "customer_sessions"

    id             = db.Column(db.Integer, primary_key=True)
    global_user_id = db.Column(db.String(64), unique=True, nullable=False)
    user_id        = db.Column(db.Integer, db.ForeignKey("users.id"))  # 关联登录用户
    start_time     = db.Column(db.DateTime, default=datetime.utcnow)
    end_time       = db.Column(db.DateTime)
    status         = db.Column(db.String(16), default="active")  # active / closed

    def to_dict(self):
        return {
            "id": self.id,
            "global_user_id": self.global_user_id,
            "user_id": self.user_id,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "status": self.status,
        }
