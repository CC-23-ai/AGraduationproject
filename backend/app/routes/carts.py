from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from app import db
from app.models.cart import Cart, CartItem
from app.models.product import Product

bp = Blueprint("carts", __name__)


@bp.post("/items")
@jwt_required()
def add_item():
    """视觉模块确认拿取后调用，把商品加入购物车。"""
    data = request.get_json()
    cart = Cart.query.filter_by(session_id=data["session_id"], status="open").first_or_404()
    product = Product.query.get_or_404(data["product_id"])

    item = CartItem.query.filter_by(cart_id=cart.id, product_id=product.id).first()
    if item:
        item.quantity += 1
        item.subtotal = item.unit_price * item.quantity
    else:
        item = CartItem(
            cart_id=cart.id,
            product_id=product.id,
            quantity=1,
            unit_price=product.price,
            subtotal=product.price,
        )
        db.session.add(item)

    db.session.commit()
    return jsonify(item.to_dict()), 201


@bp.delete("/items/<int:item_id>")
@jwt_required()
def remove_item(item_id):
    """放回商品时减少数量或删除条目。"""
    item = CartItem.query.get_or_404(item_id)
    if item.quantity > 1:
        item.quantity -= 1
        item.subtotal = item.unit_price * item.quantity
    else:
        db.session.delete(item)
    db.session.commit()
    return jsonify({"message": "ok"})
