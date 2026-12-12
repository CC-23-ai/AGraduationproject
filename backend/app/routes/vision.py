from datetime import datetime, timedelta

from flask import Blueprint, jsonify, request
from app import db
from app.models.event import BehaviorEvent
from app.models.cart import Cart, CartItem
from app.models.product import Product
from app.models.identity_binding import IdentityBinding
from app.models.identity_presence import IdentityPresence
from app.models.camera_status import CameraStatus

bp = Blueprint("vision", __name__)


@bp.get("/events")
def list_events():
    session_id = request.args.get("session_id", type=int)
    q = BehaviorEvent.query
    if session_id:
        q = q.filter_by(session_id=session_id)
    events = q.order_by(BehaviorEvent.created_at.desc()).limit(100).all()

    # 附加账号名（session -> user）
    from app.models.session import CustomerSession
    from app.models.user import User
    result = []
    for e in events:
        item = e.to_dict()
        item["username"] = None
        if e.session_id:
            s = CustomerSession.query.get(e.session_id)
            if s and s.user_id:
                u = User.query.get(s.user_id)
                if u:
                    item["username"] = u.username
        result.append(item)
    return jsonify(result)


@bp.post("/events")
def receive_event():
    """
    视觉模块推送拿取/放回候选事件。
    event_status:
      - pending    不确定，不计费
      - confirmed  直接确认，更新购物车

    会话归属（方案 B）：
      - 优先使用 visual_global_id（视觉 ReID 全局号）查 identity_bindings 得到 session_id；
      - 找不到绑定或未提供时，退回直接用请求里的 session_id。
    """
    data = request.get_json()
    session_id = data.get("session_id")
    visual_global_id = data.get("visual_global_id")

    if not session_id and visual_global_id:
        binding = IdentityBinding.query.filter_by(
            visual_global_id=visual_global_id, status="active"
        ).first()
        if binding:
            # 确认视觉身份还活跃（30 秒内有心跳），否则绑定已失效
            presence = IdentityPresence.query.filter_by(
                visual_global_id=visual_global_id
            ).first()
            if (presence is not None and
                    presence.last_seen >= datetime.utcnow() - timedelta(seconds=60)):
                session_id = binding.session_id

    if not session_id:
        return jsonify({
            "error": "无法确定会话归属：缺少 session_id，且 visual_global_id 未绑定"
        }), 400

    product_id = data.get("product_id")
    product_name = data.get("product_name")

    # 没传 product_id 时，按商品名反查后端商品（视觉侧只上报 YOLO 类别名）
    if not product_id and product_name:
        product = Product.query.filter_by(name=product_name).first()
        if product:
            product_id = product.id

    event = BehaviorEvent(
        session_id=session_id,
        camera_id=data.get("camera_id"),
        track_id=data.get("track_id"),
        visual_global_id=visual_global_id,
        product_id=product_id,
        product_name=product_name,
        event_type=data.get("event_type"),   # pickup / return
        confidence=data.get("confidence", 0.0),
        event_status=data.get("event_status", "pending"),
    )
    db.session.add(event)

    if event.event_status == "confirmed" and event.session_id and event.product_id:
        _apply_event_to_cart(event)

    db.session.commit()
    return jsonify(event.to_dict()), 201


@bp.post("/events/<int:event_id>/confirm")
def confirm_event(event_id):
    """前端人工确认或撤销待确认事件。"""
    data = request.get_json()
    event = BehaviorEvent.query.get_or_404(event_id)
    action = data.get("action")  # confirm / cancel

    if action == "confirm" and event.event_status == "pending":
        event.event_status = "confirmed"
        _apply_event_to_cart(event)
    elif action == "cancel":
        event.event_status = "cancelled"

    db.session.commit()
    return jsonify(event.to_dict())


def _apply_event_to_cart(event):
    """把确认事件同步到购物车。"""
    cart = Cart.query.filter_by(session_id=event.session_id, status="open").first()
    if not cart:
        return

    product = Product.query.get(event.product_id)
    if not product:
        return

    item = CartItem.query.filter_by(cart_id=cart.id, product_id=product.id).first()

    if event.event_type == "pickup":
        if item:
            item.quantity += 1
            item.subtotal = item.unit_price * item.quantity
        else:
            db.session.add(CartItem(
                cart_id=cart.id,
                product_id=product.id,
                quantity=1,
                unit_price=product.price,
                subtotal=product.price,
            ))
    elif event.event_type == "return" and item:
        if item.quantity > 1:
            item.quantity -= 1
            item.subtotal = item.unit_price * item.quantity
        else:
            db.session.delete(item)


@bp.post("/identities")
def report_identities():
    """视觉进程周期性上报当前活跃的全局身份列表。"""
    data = request.get_json()
    items = data.get("identities") or []
    now = datetime.utcnow()

    for item in items:
        gid = item.get("visual_global_id")
        if not gid:
            continue
        presence = IdentityPresence.query.filter_by(visual_global_id=gid).first()
        if presence:
            presence.camera_id = item.get("camera_id", presence.camera_id)
            presence.last_seen = now
        else:
            db.session.add(IdentityPresence(
                visual_global_id=gid,
                camera_id=item.get("camera_id"),
                last_seen=now,
            ))
    db.session.commit()
    return jsonify({"message": "ok"})


@bp.get("/identities")
def list_identities():
    """查询最近活跃的全局身份（前端绑定页面展示），默认最近 30 秒。"""
    since = datetime.utcnow() - timedelta(seconds=60)
    presences = (IdentityPresence.query
                 .filter(IdentityPresence.last_seen >= since)
                 .order_by(IdentityPresence.visual_global_id)
                 .all())
    return jsonify([p.to_dict() for p in presences])


@bp.post("/cameras")
def report_cameras():
    """视觉进程上报摄像头状态。"""
    data = request.get_json()
    items = data.get("cameras") or []
    now = datetime.utcnow()

    for item in items:
        cid = item.get("camera_id")
        if cid is None:
            continue
        cid = str(cid)
        cam = CameraStatus.query.filter_by(camera_id=cid).first()
        if cam:
            cam.status = item.get("status", cam.status)
            cam.last_seen = now
        else:
            db.session.add(CameraStatus(
                camera_id=cid,
                status=item.get("status", "open"),
                last_seen=now,
            ))
    db.session.commit()
    return jsonify({"message": "ok"})


@bp.get("/cameras")
def list_cameras():
    """查询所有摄像头状态（前端展示）。

    心跳超时：last_seen 超过 5 秒未更新，视为离线（offline）。
    """
    cameras = CameraStatus.query.order_by(CameraStatus.camera_id).all()
    now = datetime.utcnow()
    timeout = timedelta(seconds=5)
    result = []
    for c in cameras:
        item = c.to_dict()
        if c.last_seen and now - c.last_seen > timeout:
            item["status"] = "offline"
        result.append(item)
    return jsonify(result)
