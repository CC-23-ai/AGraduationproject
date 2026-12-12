import uuid
from datetime import datetime, timedelta

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.session import CustomerSession
from app.models.cart import Cart
from app.models.identity_binding import IdentityBinding
from app.models.identity_presence import IdentityPresence

bp = Blueprint("sessions", __name__)


@bp.post("/")
@jwt_required()
def create_session():
    user_id = int(get_jwt_identity())
    global_user_id = "User_" + uuid.uuid4().hex[:8].upper()
    session = CustomerSession(global_user_id=global_user_id, user_id=user_id)
    db.session.add(session)
    db.session.flush()
    cart = Cart(session_id=session.id)
    db.session.add(cart)
    db.session.commit()
    return jsonify(session.to_dict()), 201


@bp.get("/my")
@jwt_required()
def my_session():
    """返回当前用户最近的活跃会话（含购物车）。"""
    user_id = int(get_jwt_identity())
    session = (CustomerSession.query
               .filter_by(user_id=user_id, status="active")
               .order_by(CustomerSession.id.desc())
               .first())
    if not session:
        return jsonify(None)
    cart = Cart.query.filter_by(session_id=session.id, status="open").first()
    items = []
    total = 0.0
    if cart:
        items = [i.to_dict() for i in cart.items]
        total = float(sum(i.subtotal for i in cart.items))
    return jsonify({
        **session.to_dict(),
        "cart_id": cart.id if cart else None,
        "items": items,
        "total": total,
    })


@bp.get("/my/orders")
@jwt_required()
def my_orders():
    """返回当前用户的所有订单。"""
    from app.models.order import Order
    user_id = int(get_jwt_identity())
    sessions = CustomerSession.query.filter_by(user_id=user_id).all()
    session_ids = [s.id for s in sessions]
    orders = (Order.query
              .filter(Order.session_id.in_(session_ids))
              .order_by(Order.created_at.desc())
              .all())
    return jsonify([o.to_dict() for o in orders])


@bp.get("/<int:session_id>")
@jwt_required()
def get_session(session_id):
    s = CustomerSession.query.get_or_404(session_id)
    return jsonify(s.to_dict())


@bp.get("/<int:session_id>/cart")
@jwt_required()
def get_session_cart(session_id):
    cart = Cart.query.filter_by(session_id=session_id, status="open").first_or_404()
    return jsonify({
        "cart_id": cart.id,
        "session_id": session_id,
        "items": [i.to_dict() for i in cart.items],
        "total": float(sum(i.subtotal for i in cart.items)),
    })


@bp.post("/<int:session_id>/bind")
@jwt_required()
def bind_identity(session_id):
    """把视觉 ReID 全局号（如 User_001）绑定到某个会话（账号）。"""
    data = request.get_json()
    visual_global_id = (data.get("visual_global_id") or "").strip()
    if not visual_global_id:
        return jsonify({"error": "缺少 visual_global_id"}), 400

    session = CustomerSession.query.get_or_404(session_id)

    # 校验会话归属：用户只能绑定自己的会话
    user_id = int(get_jwt_identity())
    if session.user_id != user_id:
        return jsonify({"error": "只能绑定自己的会话"}), 403

    # 释放该会话之前的活跃绑定（一个会话同时只绑一个全局号）
    for old in IdentityBinding.query.filter_by(
        session_id=session_id, status="active"
    ).all():
        old.status = "released"

    # 复用该全局号已有的记录（visual_global_id 唯一，直接 insert 会撞约束）
    binding = IdentityBinding.query.filter_by(
        visual_global_id=visual_global_id
    ).first()
    if binding:
        binding.session_id = session.id
        binding.user_id = session.user_id
        binding.status = "active"
        binding.bound_at = datetime.utcnow()
    else:
        binding = IdentityBinding(
            visual_global_id=visual_global_id,
            session_id=session.id,
            user_id=session.user_id,
            status="active",
        )
        db.session.add(binding)

    db.session.commit()
    return jsonify(binding.to_dict()), 201


@bp.delete("/<int:session_id>/bind")
@jwt_required()
def unbind_identity(session_id):
    """解绑某会话的视觉身份。"""
    bindings = IdentityBinding.query.filter_by(
        session_id=session_id, status="active"
    ).all()
    for b in bindings:
        b.status = "released"
    db.session.commit()
    return jsonify({"message": "ok"})


@bp.get("/bindings")
@jwt_required()
def list_bindings():
    """列出所有活跃绑定；绑定的视觉身份超过 30 秒没心跳则视为已失效。"""
    bindings = IdentityBinding.query.filter_by(status="active").all()
    now = datetime.utcnow()
    since = now - timedelta(seconds=60)
    result = []
    for b in bindings:
        item = b.to_dict()
        presence = IdentityPresence.query.filter_by(
            visual_global_id=b.visual_global_id
        ).first()
        if presence is None or presence.last_seen < since:
            item["status"] = "released"   # 视觉侧已释放身份，绑定视为失效
        result.append(item)
    return jsonify(result)


@bp.get("/active")
@jwt_required()
def list_active_sessions():
    """列出当前登录用户的活跃会话，供用户自助绑定身份。"""
    from app.models.user import User
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    username = user.username if user else None
    sessions = (CustomerSession.query
                .filter_by(user_id=user_id, status="active")
                .order_by(CustomerSession.id.desc())
                .all())
    result = []
    for s in sessions:
        result.append({
            **s.to_dict(),
            "username": username,
        })
    return jsonify(result)
