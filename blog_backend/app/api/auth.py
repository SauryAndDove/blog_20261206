from flask import Blueprint, g, jsonify, request
from app.models.user import User
from app.utils.auth_util import generate_token, jwt_required

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/login", methods=["POST"])
def login():
    """管理员登录，返回 JWT Token"""
    data = request.get_json() or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    if not username or not password:
        return jsonify({"code": 400, "message": "用户名和密码不能为空", "data": None}), 400

    user = User.find_by_username(username)
    if not User.verify_password(user, password):
        return jsonify({"code": 401, "message": "用户名或密码错误", "data": None}), 401

    User.update_last_login(user["_id"])
    token = generate_token(user["_id"], user["username"])
    return jsonify({
        "code": 200,
        "message": "登录成功",
        "data": {
            "token": token,
            "user": User.to_public_dict(user),
        },
    })


@auth_bp.route("/me", methods=["GET"])
@jwt_required
def get_me():
    """获取当前登录用户信息"""
    user = User.find_by_id(g.current_user["id"])
    if not user:
        return jsonify({"code": 404, "message": "用户不存在", "data": None}), 404
    return jsonify({"code": 200, "message": "success", "data": User.to_public_dict(user)})


@auth_bp.route("/password", methods=["PUT"])
@jwt_required
def change_password():
    """修改管理员密码"""
    data = request.get_json() or {}
    old_password = data.get("old_password") or ""
    new_password = data.get("new_password") or ""

    if not old_password or not new_password:
        return jsonify({"code": 400, "message": "原密码和新密码不能为空", "data": None}), 400
    if len(new_password) < 6:
        return jsonify({"code": 400, "message": "新密码长度不能少于 6 位", "data": None}), 400

    user = User.find_by_id(g.current_user["id"])
    if not User.verify_password(user, old_password):
        return jsonify({"code": 400, "message": "原密码错误", "data": None}), 400

    User.update_password(user["_id"], new_password)
    return jsonify({"code": 200, "message": "密码修改成功", "data": None})


@auth_bp.route("/profile", methods=["PUT"])
@jwt_required
def update_profile():
    """更新管理员资料（头像）"""
    data = request.get_json() or {}
    if not User.update_profile(g.current_user["id"], data):
        return jsonify({"code": 400, "message": "无有效更新字段", "data": None}), 400
    user = User.find_by_id(g.current_user["id"])
    return jsonify({"code": 200, "message": "更新成功", "data": User.to_public_dict(user)})
