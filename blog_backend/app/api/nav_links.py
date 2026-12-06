from datetime import datetime, timezone
from bson import ObjectId
from bson.errors import InvalidId
from flask import Blueprint, jsonify, request
from app.extensions import mongo
from app.utils.auth_util import jwt_required

nav_links_bp = Blueprint("nav_links", __name__, url_prefix="/api/nav-links")


def _to_oid(item_id):
    try:
        return ObjectId(item_id)
    except (InvalidId, TypeError):
        return None


def _normalize_url(url):
    url = (url or "").strip()
    if url and not url.lower().startswith(("http://", "https://")):
        return f"https://{url}"
    return url


@nav_links_bp.route("/", methods=["GET"])
def list_nav_links():
    """获取导航链接列表（支持 ?category=xxx），同时返回全部分类"""
    category = request.args.get("category")
    query = {"category": category} if category else {}

    items = list(
        mongo.db.nav_links.find(query).sort([("sort_order", 1), ("created_at", -1)])
    )
    categories = sorted(mongo.db.nav_links.distinct("category"))

    return jsonify({
        "code": 200,
        "message": "success",
        "data": {
            "items": items,
            "categories": categories,
        },
    })


@nav_links_bp.route("/", methods=["POST"])
@jwt_required
def create_nav_link():
    """新增导航链接"""
    data = request.get_json() or {}
    title = (data.get("title") or "").strip()
    url = _normalize_url(data.get("url"))
    if not title or not url:
        return jsonify({"code": 400, "message": "名称和链接不能为空", "data": None}), 400

    now = datetime.now(timezone.utc)
    doc = {
        "title": title,
        "url": url,
        "description": (data.get("description") or "").strip(),
        "category": (data.get("category") or "常用").strip() or "常用",
        "icon": (data.get("icon") or "").strip(),
        "sort_order": int(data.get("sort_order", 0) or 0),
        "created_at": now,
        "updated_at": now,
    }
    result = mongo.db.nav_links.insert_one(doc)
    return jsonify({
        "code": 201,
        "message": "创建成功",
        "data": {"id": str(result.inserted_id)},
    }), 201


@nav_links_bp.route("/<link_id>", methods=["PUT"])
@jwt_required
def update_nav_link(link_id):
    """编辑导航链接"""
    oid = _to_oid(link_id)
    if not oid:
        return jsonify({"code": 404, "message": "导航链接不存在", "data": None}), 404

    data = request.get_json() or {}
    allowed = ["title", "url", "description", "category", "icon", "sort_order"]
    update_data = {k: data[k] for k in allowed if k in data}
    if not update_data:
        return jsonify({"code": 400, "message": "无有效更新字段", "data": None}), 400

    if "url" in update_data:
        update_data["url"] = _normalize_url(update_data["url"])
    if "sort_order" in update_data:
        update_data["sort_order"] = int(update_data["sort_order"] or 0)
    update_data["updated_at"] = datetime.now(timezone.utc)

    result = mongo.db.nav_links.update_one({"_id": oid}, {"$set": update_data})
    if result.matched_count == 0:
        return jsonify({"code": 404, "message": "导航链接不存在", "data": None}), 404

    return jsonify({"code": 200, "message": "更新成功", "data": None})


@nav_links_bp.route("/<link_id>", methods=["DELETE"])
@jwt_required
def delete_nav_link(link_id):
    """删除导航链接"""
    oid = _to_oid(link_id)
    if not oid:
        return jsonify({"code": 404, "message": "导航链接不存在", "data": None}), 404

    result = mongo.db.nav_links.delete_one({"_id": oid})
    if result.deleted_count == 0:
        return jsonify({"code": 404, "message": "导航链接不存在", "data": None}), 404

    return jsonify({"code": 200, "message": "删除成功", "data": None})
