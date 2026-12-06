import re

from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, get_jwt
from app import db, limiter
from app.models.user import User
from app.utils.auth import admin_required

bp = Blueprint("auth", __name__)

USERNAME_RE = re.compile(r'^[a-zA-Z0-9_一-龥]{2,32}$')


@bp.post("/signup")
@limiter.limit("5 per minute; 20 per hour")
def signup():
    """用户自助注册，角色固定为 user。"""
    data = request.get_json()
    if not data.get("username") or not data.get("password"):
        return jsonify({"error": "用户名和密码不能为空"}), 400
    if not USERNAME_RE.match(data["username"]):
        return jsonify({"error": "用户名只能包含字母、数字、下划线或中文，2~32 位"}), 400
    if len(data["password"]) < 6:
        return jsonify({"error": "密码至少 6 位"}), 400
    if User.query.filter_by(username=data["username"]).first():
        return jsonify({"error": "用户名已存在"}), 400

    user = User(username=data["username"], role="user")
    user.set_password(data["password"])
    db.session.add(user)
    db.session.commit()
    return jsonify(user.to_dict()), 201


@bp.post("/register")
@admin_required
def register():
    """仅管理员可注册新用户。"""
    data = request.get_json()
    if User.query.filter_by(username=data["username"]).first():
        return jsonify({"error": "用户名已存在"}), 400

    user = User(
        username=data["username"],
        role=data.get("role", "user"),
    )
    user.set_password(data["password"])
    db.session.add(user)
    db.session.commit()
    return jsonify(user.to_dict()), 201


@bp.post("/login")
@limiter.limit("10 per minute; 50 per hour")
def login():
    data = request.get_json()
    user = User.query.filter_by(username=data.get("username")).first()

    if not user or not user.check_password(data.get("password", "")):
        return jsonify({"error": "用户名或密码错误"}), 401

    token = create_access_token(
        identity=str(user.id),
        additional_claims={"role": user.role, "username": user.username},
    )
    return jsonify({
        "access_token": token,
        "user": user.to_dict(),
    })


@bp.put("/password")
@jwt_required()
def change_password():
    """用户修改自己的密码。"""
    data = request.get_json()
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)

    if not user.check_password(data.get("old_password", "")):
        return jsonify({"error": "原密码错误"}), 400

    new_pwd = data.get("new_password", "")
    if len(new_pwd) < 6:
        return jsonify({"error": "新密码至少 6 位"}), 400

    user.set_password(new_pwd)
    db.session.commit()
    return jsonify({"message": "密码修改成功"})


@bp.get("/me")
@jwt_required()
def me():
    user_id = get_jwt_identity()
    user = User.query.get_or_404(int(user_id))
    return jsonify(user.to_dict())


@bp.get("/users")
@admin_required
def list_users():
    users = User.query.order_by(User.id).all()
    return jsonify([u.to_dict() for u in users])
