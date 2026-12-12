from datetime import datetime
from app import db


class IdentityBinding(db.Model):
    """视觉全局身份（User_001）与账号会话（session）的绑定关系。

    方案 B 的核心表：ReID 生成的稳定全局号 visual_global_id，
    在这里与登录账号的 customer_sessions 关联。
    """
    __tablename__ = "identity_bindings"

    id               = db.Column(db.Integer, primary_key=True)
    visual_global_id = db.Column(db.String(64), unique=True, nullable=False)  # 视觉全局号，如 User_001
    session_id       = db.Column(db.Integer, db.ForeignKey("customer_sessions.id"))
    user_id          = db.Column(db.Integer, db.ForeignKey("users.id"))
    status           = db.Column(db.String(16), default="active")  # active / released
    bound_at         = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "visual_global_id": self.visual_global_id,
            "session_id": self.session_id,
            "user_id": self.user_id,
            "status": self.status,
            "bound_at": self.bound_at.isoformat() if self.bound_at else None,
        }
