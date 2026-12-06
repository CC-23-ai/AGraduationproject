from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from app import db
from app.models.product import Product
from app.utils.auth import admin_required

bp = Blueprint("products", __name__)


@bp.get("/")
def list_products():
    products = Product.query.filter_by(status="active").all()
    return jsonify([p.to_dict() for p in products])


@bp.get("/<int:product_id>")
def get_product(product_id):
    p = Product.query.get_or_404(product_id)
    return jsonify(p.to_dict())


@bp.post("/")
@admin_required
def create_product():
    data = request.get_json()
    p = Product(
        product_code=data["product_code"],
        name=data["name"],
        category=data.get("category"),
        price=data["price"],
        image=data.get("image"),
    )
    db.session.add(p)
    db.session.commit()
    return jsonify(p.to_dict()), 201
