import os

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from app import db
from app.models.product import Product
from app.utils.auth import admin_required

bp = Blueprint("products", __name__)

# 训练商品名配置文件（训练脚本读它自动生成 data.yaml）
_TRAIN_NAME_FILE = os.path.abspath(os.path.join(
    os.path.dirname(__file__), "..", "..", "..", "datasets", "product_name.txt"
))
# 已训练完成的商品名（训练脚本训练后写入）
_TRAINED_NAME_FILE = os.path.abspath(os.path.join(
    os.path.dirname(__file__), "..", "..", "..", "datasets", "trained_name.txt"
))


def _read_train_name():
    if os.path.isfile(_TRAIN_NAME_FILE):
        with open(_TRAIN_NAME_FILE, "r", encoding="utf-8") as f:
            return f.read().strip()
    return ""


def _read_trained_name():
    if os.path.isfile(_TRAINED_NAME_FILE):
        with open(_TRAINED_NAME_FILE, "r", encoding="utf-8") as f:
            return f.read().strip()
    return ""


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


@bp.delete("/<int:product_id>")
@admin_required
def delete_product(product_id):
    """下架商品（软删除，status 改为 inactive，不再出现在列表）。"""
    p = Product.query.get_or_404(product_id)
    p.status = "inactive"
    db.session.commit()
    return jsonify({"message": "ok"})


@bp.get("/train-name")
@admin_required
def get_train_name():
    """读取当前训练商品名（训练脚本据此生成 data.yaml）。"""
    return jsonify({"name": _read_train_name()})


@bp.post("/train-name")
@admin_required
def set_train_name():
    """设置训练商品名，保存到 datasets/product_name.txt。"""
    data = request.get_json()
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "商品名不能为空"}), 400
    os.makedirs(os.path.dirname(_TRAIN_NAME_FILE), exist_ok=True)
    with open(_TRAIN_NAME_FILE, "w", encoding="utf-8") as f:
        f.write(name)
    return jsonify({"message": "ok", "name": name})


@bp.get("/trained-name")
@admin_required
def get_trained_name():
    """读取已训练完成的商品名（训练脚本训练后写入）。"""
    return jsonify({"name": _read_trained_name()})
