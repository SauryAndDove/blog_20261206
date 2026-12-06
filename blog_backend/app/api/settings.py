from flask import Blueprint, jsonify, request
from app.extensions import mongo
from app.utils.auth_util import jwt_required

settings_bp = Blueprint("settings", __name__, url_prefix="/api/settings")

DEFAULT_SETTINGS = {
    "blog_name": "秋刀鱼的博客站",
    "author_bio": "",
    "github_url": "",
    "notice": "",
    "email": "",
    "icp": "",
}
ALLOWED_FIELDS = list(DEFAULT_SETTINGS.keys())


@settings_bp.route("/", methods=["GET"])
def get_settings():
    """获取站点设置（公开）"""
    doc = mongo.db.site_settings.find_one()
    if not doc:
        return jsonify({"code": 200, "message": "success", "data": DEFAULT_SETTINGS})
    return jsonify({"code": 200, "message": "success", "data": doc})


@settings_bp.route("/", methods=["PUT"])
@jwt_required
def update_settings():
    """更新站点设置（管理员）"""
    data = request.get_json() or {}
    update_data = {k: data[k] for k in ALLOWED_FIELDS if k in data}
    if not update_data:
        return jsonify({"code": 400, "message": "无有效更新字段", "data": None}), 400

    existing = mongo.db.site_settings.find_one()
    if existing:
        mongo.db.site_settings.update_one({"_id": existing["_id"]}, {"$set": update_data})
    else:
        doc = {**DEFAULT_SETTINGS, **update_data}
        mongo.db.site_settings.insert_one(doc)

    updated = mongo.db.site_settings.find_one()
    return jsonify({"code": 200, "message": "更新成功", "data": updated})
