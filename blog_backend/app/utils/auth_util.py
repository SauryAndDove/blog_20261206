from datetime import datetime, timedelta, timezone
from functools import wraps
import jwt
from flask import current_app, g, jsonify, request


def generate_token(user_id, username):
    now = datetime.now(timezone.utc)
    hours = current_app.config.get("JWT_EXPIRES_HOURS", 168)
    payload = {
        "sub": str(user_id),
        "username": username,
        "iat": now,
        "exp": now + timedelta(hours=hours),
    }
    return jwt.encode(payload, current_app.config["JWT_SECRET"], algorithm="HS256")


def decode_token(token):
    try:
        return jwt.decode(
            token,
            current_app.config["JWT_SECRET"],
            algorithms=["HS256"],
        )
    except jwt.PyJWTError:
        return None


def jwt_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"code": 401, "message": "未登录或缺少认证令牌", "data": None}), 401

        token = auth_header[7:].strip()
        payload = decode_token(token)
        if not payload:
            return jsonify({"code": 401, "message": "登录已过期或令牌无效", "data": None}), 401

        g.current_user = {
            "id": payload["sub"],
            "username": payload["username"],
        }
        return fn(*args, **kwargs)

    return wrapper
