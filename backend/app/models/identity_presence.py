from datetime import datetime
from app import db


class IdentityPresence(db.Model):
    """视觉进程上报的当前活跃全局身份（供前端绑定页面展示）。

    视觉进程周期性上报画面里正在出现的全局号（User_001 等），
    前端据此列出「当前有哪些人」，以便绑定到账号会话。
    """
    __tablename__ = "identity_presence"

    id               = db.Column(db.Integer, primary_key=True)
    visual_global_id = db.Column(db.String(64), unique=True, nullable=False)
    camera_id        = db.Column(db.String(32))
    last_seen        = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "visual_global_id": self.visual_global_id,
            "camera_id": self.camera_id,
            "last_seen": self.last_seen.isoformat() if self.last_seen else None,
        }
