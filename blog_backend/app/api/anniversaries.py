from datetime import datetime, timezone
from bson import ObjectId
from bson.errors import InvalidId
from flask import Blueprint, jsonify, request
from app.extensions import mongo
from app.utils.auth_util import jwt_required

anniversaries_bp = Blueprint("anniversaries", __name__, url_prefix="/api/anniversaries")

VALID_MODES = {"countup", "countdown", "annual"}


def _to_oid(item_id):
    try:
        return ObjectId(item_id)
    except (InvalidId, TypeError):
        return None


def _is_valid_date(date_str):
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except (ValueError, TypeError):
        return False


@anniversaries_bp.route("/", methods=["GET"])
def list_anniversaries():
    """获取纪念日列表（置顶优先，按日期排序）"""
    items = list(
        mongo.db.anniversaries.find().sort([("is_pinned", -1), ("date", 1), ("created_at", -1)])
    )
    return jsonify({"code": 200, "message": "success", "data": {"items": items}})


@anniversaries_bp.route("/", methods=["POST"])
@jwt_required
def create_anniversary():
    """新增纪念日"""
    data = request.get_json() or {}
    title = (data.get("title") or "").strip()
    date_str = (data.get("date") or "").strip()
    mode = data.get("mode", "countup")

    if not title:
        return jsonify({"code": 400, "message": "纪念日标题不能为空", "data": None}), 400
    if not _is_valid_date(date_str):
        return jsonify({"code": 400, "message": "日期格式必须为 YYYY-MM-DD", "data": None}), 400
    if mode not in VALID_MODES:
        return jsonify({"code": 400, "message": f"mode 仅支持: {', '.join(sorted(VALID_MODES))}", "data": None}), 400

    now = datetime.now(timezone.utc)
    doc = {
        "title": title,
        "date": date_str,
        "mode": mode,
        "description": (data.get("description") or "").strip(),
        "is_pinned": bool(data.get("is_pinned", False)),
        "created_at": now,
        "updated_at": now,
    }
    result = mongo.db.anniversaries.insert_one(doc)
    return jsonify({
        "code": 201,
        "message": "创建成功",
        "data": {"id": str(result.inserted_id)},
    }), 201


@anniversaries_bp.route("/<item_id>", methods=["PUT"])
@jwt_required
def update_anniversary(item_id):
    """编辑纪念日"""
    oid = _to_oid(item_id)
    if not oid:
        return jsonify({"code": 404, "message": "纪念日不存在", "data": None}), 404

    data = request.get_json() or {}
    allowed = ["title", "date", "mode", "description", "is_pinned"]
    update_data = {k: data[k] for k in allowed if k in data}
    if not update_data:
        return jsonify({"code": 400, "message": "无有效更新字段", "data": None}), 400

    if "date" in update_data and not _is_valid_date(update_data["date"]):
        return jsonify({"code": 400, "message": "日期格式必须为 YYYY-MM-DD", "data": None}), 400
    if "mode" in update_data and update_data["mode"] not in VALID_MODES:
        return jsonify({"code": 400, "message": f"mode 仅支持: {', '.join(sorted(VALID_MODES))}", "data": None}), 400
    if "is_pinned" in update_data:
        update_data["is_pinned"] = bool(update_data["is_pinned"])

    update_data["updated_at"] = datetime.now(timezone.utc)
    result = mongo.db.anniversaries.update_one({"_id": oid}, {"$set": update_data})
    if result.matched_count == 0:
        return jsonify({"code": 404, "message": "纪念日不存在", "data": None}), 404

    return jsonify({"code": 200, "message": "更新成功", "data": None})


@anniversaries_bp.route("/<item_id>", methods=["DELETE"])
@jwt_required
def delete_anniversary(item_id):
    """删除纪念日"""
    oid = _to_oid(item_id)
    if not oid:
        return jsonify({"code": 404, "message": "纪念日不存在", "data": None}), 404

    result = mongo.db.anniversaries.delete_one({"_id": oid})
    if result.deleted_count == 0:
        return jsonify({"code": 404, "message": "纪念日不存在", "data": None}), 404

    return jsonify({"code": 200, "message": "删除成功", "data": None})
