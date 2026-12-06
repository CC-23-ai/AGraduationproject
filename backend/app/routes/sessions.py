import uuid
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.session import CustomerSession
from app.models.cart import Cart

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
