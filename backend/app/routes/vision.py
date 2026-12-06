from flask import Blueprint, jsonify, request
from app import db
from app.models.event import BehaviorEvent
from app.models.cart import Cart, CartItem
from app.models.product import Product

bp = Blueprint("vision", __name__)


@bp.get("/events")
def list_events():
    session_id = request.args.get("session_id", type=int)
    q = BehaviorEvent.query
    if session_id:
        q = q.filter_by(session_id=session_id)
    events = q.order_by(BehaviorEvent.created_at.desc()).limit(100).all()
    return jsonify([e.to_dict() for e in events])


@bp.post("/events")
def receive_event():
    """
    视觉模块推送拿取/放回候选事件。
    event_status:
      - pending    不确定，不计费
      - confirmed  直接确认，更新购物车
    """
    data = request.get_json()

    event = BehaviorEvent(
        session_id=data.get("session_id"),
        camera_id=data.get("camera_id"),
        track_id=data.get("track_id"),
        product_id=data.get("product_id"),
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
