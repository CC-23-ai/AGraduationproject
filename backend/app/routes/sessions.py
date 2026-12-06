import uuid
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from app import db
from app.models.session import CustomerSession
from app.models.cart import Cart

bp = Blueprint("sessions", __name__)


@bp.post("/")
@jwt_required()
def create_session():
    global_user_id = "User_" + uuid.uuid4().hex[:8].upper()
    session = CustomerSession(global_user_id=global_user_id)
    db.session.add(session)
    db.session.flush()
    cart = Cart(session_id=session.id)
    db.session.add(cart)
    db.session.commit()
    return jsonify(session.to_dict()), 201


@bp.get("/<int:session_id>")
def get_session(session_id):
    s = CustomerSession.query.get_or_404(session_id)
    return jsonify(s.to_dict())


@bp.get("/<int:session_id>/cart")
def get_session_cart(session_id):
    cart = Cart.query.filter_by(session_id=session_id, status="open").first_or_404()
    return jsonify({
        "cart_id": cart.id,
        "session_id": session_id,
        "items": [i.to_dict() for i in cart.items],
        "total": float(sum(i.subtotal for i in cart.items)),
    })
