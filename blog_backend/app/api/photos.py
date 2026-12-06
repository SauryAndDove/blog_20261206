from datetime import datetime, timezone
from bson import ObjectId
from bson.errors import InvalidId
from flask import Blueprint, jsonify, request
from app.extensions import mongo
from app.utils.auth_util import jwt_required

photos_bp = Blueprint("photos", __name__, url_prefix="/api/photos")


def _to_oid(item_id):
    try:
        return ObjectId(item_id)
    except (InvalidId, TypeError):
        return None


def _extract_urls(data):
    """同时兼容多图 urls 数组与单图 url 字符串"""
    raw_urls = data.get("urls")
    if isinstance(raw_urls, list):
        urls = [str(u).strip() for u in raw_urls if str(u).strip()]
    else:
        single = (data.get("url") or "").strip()
        urls = [single] if single else []
    return urls


def _normalize_doc(doc):
    urls = doc.get("urls")
    if not isinstance(urls, list) or not urls:
        single = (doc.get("url") or "").strip()
        urls = [single] if single else []
    doc["urls"] = urls
    doc["url"] = urls[0] if urls else ""
    return doc


@photos_bp.route("/", methods=["GET"])
def list_photos():
    """获取照片墙列表（支持 ?album=xxx&page=1&per_page=20），同时返回全部相册列表"""
    album = request.args.get("album")
    page = max(1, request.args.get("page", default=1, type=int))
    per_page = max(1, min(request.args.get("per_page", default=20, type=int), 100))

    query = {"album": album} if album else {}
    total = mongo.db.photos.count_documents(query)
    skip = (page - 1) * per_page

    cursor = (
        mongo.db.photos.find(query)
        .sort([("taken_at", -1), ("created_at", -1)])
        .skip(skip)
        .limit(per_page)
    )
    items = [_normalize_doc(doc) for doc in cursor]
    albums = sorted(mongo.db.photos.distinct("album"))

    return jsonify({
        "code": 200,
        "message": "success",
        "data": {
            "items": items,
            "total": total,
            "page": page,
            "per_page": per_page,
            "albums": albums,
        },
    })


@photos_bp.route("/", methods=["POST"])
@jwt_required
def create_photo():
    """添加照片组（支持单张 url 或多张 urls 数组）"""
    data = request.get_json() or {}
    urls = _extract_urls(data)
    if not urls:
        return jsonify({"code": 400, "message": "至少需要上传一张图片", "data": None}), 400

    now = datetime.now(timezone.utc)
    taken_at = (data.get("taken_at") or "").strip() or now.strftime("%Y-%m-%d")
    doc = {
        "url": urls[0],
        "urls": urls,
        "title": (data.get("title") or "").strip(),
        "description": (data.get("description") or "").strip(),
        "album": (data.get("album") or "默认相册").strip() or "默认相册",
        "taken_at": taken_at,
        "created_at": now,
        "updated_at": now,
    }
    result = mongo.db.photos.insert_one(doc)
    return jsonify({
        "code": 201,
        "message": "创建成功",
        "data": {"id": str(result.inserted_id)},
    }), 201


@photos_bp.route("/<photo_id>", methods=["PUT"])
@jwt_required
def update_photo(photo_id):
    """编辑照片组信息"""
    oid = _to_oid(photo_id)
    if not oid:
        return jsonify({"code": 404, "message": "照片不存在", "data": None}), 404

    data = request.get_json() or {}
    allowed = ["title", "description", "album", "taken_at"]
    update_data = {k: data[k] for k in allowed if k in data}

    if "urls" in data or "url" in data:
        urls = _extract_urls(data)
        if not urls:
            return jsonify({"code": 400, "message": "至少保留一张图片", "data": None}), 400
        update_data["urls"] = urls
        update_data["url"] = urls[0]

    if not update_data:
        return jsonify({"code": 400, "message": "无有效更新字段", "data": None}), 400

    update_data["updated_at"] = datetime.now(timezone.utc)
    result = mongo.db.photos.update_one({"_id": oid}, {"$set": update_data})
    if result.matched_count == 0:
        return jsonify({"code": 404, "message": "照片不存在", "data": None}), 404

    return jsonify({"code": 200, "message": "更新成功", "data": None})


@photos_bp.route("/<photo_id>", methods=["DELETE"])
@jwt_required
def delete_photo(photo_id):
    """删除照片记录"""
    oid = _to_oid(photo_id)
    if not oid:
        return jsonify({"code": 404, "message": "照片不存在", "data": None}), 404

    result = mongo.db.photos.delete_one({"_id": oid})
    if result.deleted_count == 0:
        return jsonify({"code": 404, "message": "照片不存在", "data": None}), 404

    return jsonify({"code": 200, "message": "删除成功", "data": None})
