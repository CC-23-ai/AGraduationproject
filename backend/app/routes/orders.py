import uuid
from datetime import datetime
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from app import db
from app.models.cart import Cart
from app.models.order import Order, OrderItem

bp = Blueprint("orders", __name__)


@bp.post("/")
@jwt_required()
def create_order():
    """根据购物车生成订单，金额由后端计算。"""
    data = request.get_json()
    cart = Cart.query.filter_by(session_id=data["session_id"], status="open").first_or_404()

    if not cart.items:
        return jsonify({"error": "购物车为空"}), 400

    order_no = datetime.utcnow().strftime("%Y%m%d%H%M%S") + uuid.uuid4().hex[:6].upper()
    total = sum(i.subtotal for i in cart.items)

    order = Order(
        order_no=order_no,
        session_id=cart.session_id,
        total_amount=total,
    )
    db.session.add(order)
    db.session.flush()

    for ci in cart.items:
        db.session.add(OrderItem(
            order_id=order.id,
            product_id=ci.product_id,
            product_name=ci.product.name,
            quantity=ci.quantity,
            unit_price=ci.unit_price,
            subtotal=ci.subtotal,
        ))

    cart.status = "checked_out"
    # 结账后自动创建新的购物车，方便同一会话继续购物
    db.session.add(Cart(session_id=cart.session_id, status="open"))
    db.session.commit()
    return jsonify(order.to_dict()), 201


@bp.get("/<order_no>")
@jwt_required()
def get_order(order_no):
    order = Order.query.filter_by(order_no=order_no).first_or_404()
    return jsonify(order.to_dict())
