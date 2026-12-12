# -*- coding: utf-8 -*-
"""把视觉事件 POST 到 Flask 后端。"""
import json
import urllib.request
import urllib.error


BACKEND_URL = "http://127.0.0.1:5000"


def post_event(
    session_id: int,
    camera_id: str,
    track_id,
    product_name: str,
    event_type: str,
    confidence: float,
    event_status: str = "pending",
    product_id: int = None,
    visual_global_id: str = None,
):
    """
    推送一条行为事件到后端 /api/vision/events。
    product_id 未知时传 None，后端查找商品名对应 ID。
    visual_global_id 为视觉 ReID 全局号（方案 B），后端据此归因到账号会话；
    传 None 时退回 session_id。
    """
    payload = {
        "session_id": session_id,
        "camera_id": camera_id,
        "track_id": str(track_id) if track_id is not None else None,
        "visual_global_id": visual_global_id,
        "product_id": product_id,
        "product_name": product_name,
        "event_type": event_type,
        "confidence": confidence,
        "event_status": event_status,
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        BACKEND_URL + "/api/vision/events",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=3) as resp:
            return json.loads(resp.read())
    except urllib.error.URLError as e:
        print("[event_client] 推送失败：", e)
        return None


def post_identities(identities):
    """上报当前活跃的全局身份列表到后端 /api/vision/identities。

    identities: [{"visual_global_id": "User_001", "camera_id": "cam0"}, ...]
    """
    payload = {"identities": identities}
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        BACKEND_URL + "/api/vision/identities",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=3) as resp:
            return json.loads(resp.read())
    except urllib.error.URLError as e:
        print("[event_client] 身份上报失败：", e)
        return None


def post_cameras(cameras):
    """上报摄像头状态到后端 /api/vision/cameras。

    cameras: [{"camera_id": "0", "status": "open"}, ...]
    """
    payload = {"cameras": cameras}
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        BACKEND_URL + "/api/vision/cameras",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=3) as resp:
            return json.loads(resp.read())
    except urllib.error.URLError as e:
        print("[event_client] 摄像头上报失败：", e)
        return None
