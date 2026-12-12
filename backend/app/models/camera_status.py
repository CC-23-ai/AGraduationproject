from datetime import datetime
from app import db


class CameraStatus(db.Model):
    """视觉进程上报的摄像头状态（供前端「摄像头状态」页面展示）。"""
    __tablename__ = "camera_status"

    id        = db.Column(db.Integer, primary_key=True)
    camera_id = db.Column(db.String(32), unique=True, nullable=False)
    status    = db.Column(db.String(16), default="open")  # open / failed
    last_seen = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "camera_id": self.camera_id,
            "status": self.status,
            "last_seen": self.last_seen.isoformat() if self.last_seen else None,
        }
