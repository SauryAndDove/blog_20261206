from flask import Blueprint, jsonify, request
from app.models.article import Article
from app.utils.auth_util import jwt_required

articles_bp = Blueprint("articles", __name__, url_prefix="/api/articles")


@articles_bp.route("/", methods=["GET"])
def get_articles():
    """前台文章列表：支持 ?category=xxx&tag=xxx&q=关键词&page=1&per_page=10"""
    category = request.args.get("category")
    tag = request.args.get("tag")
    keyword = request.args.get("q")
    page = request.args.get("page", default=1, type=int)
    per_page = request.args.get("per_page", default=10, type=int)

    articles, total = Article.get_published_list(
        category=category, tag=tag, keyword=keyword, page=page, per_page=per_page
    )
    return jsonify({
        "code": 200,
        "message": "success",
        "data": {
            "items": articles,
            "total": total,
            "page": page,
            "per_page": per_page,
        },
    })


@articles_bp.route("/meta", methods=["GET"])
def get_articles_meta():
    """获取分类统计、标签统计、文章总数、总阅读量"""
    return jsonify({"code": 200, "message": "success", "data": Article.get_meta()})


@articles_bp.route("/archive", methods=["GET"])
def get_articles_archive():
    """获取按年月分组的文章归档"""
    return jsonify({"code": 200, "message": "success", "data": Article.get_archive()})


@articles_bp.route("/admin", methods=["GET"])
@jwt_required
def get_admin_articles():
    """后台文章管理列表：支持 ?status=all|published|draft|trash&category=xxx&q=关键词&page=1&per_page=10"""
    status = request.args.get("status", default="all")
    category = request.args.get("category")
    keyword = request.args.get("q")
    page = request.args.get("page", default=1, type=int)
    per_page = request.args.get("per_page", default=10, type=int)

    articles, total = Article.get_admin_list(
        status=status, category=category, keyword=keyword, page=page, per_page=per_page
    )
    return jsonify({
        "code": 200,
        "message": "success",
        "data": {
            "items": articles,
            "total": total,
            "page": page,
            "per_page": per_page,
        },
    })


@articles_bp.route("/admin/<article_id>", methods=["GET"])
@jwt_required
def get_admin_article_detail(article_id):
    """后台编辑读取文章详情（含草稿，不增加阅读量）"""
    article = Article.get_by_id(article_id, increment_views=False, published_only=False)
    if not article:
        return jsonify({"code": 404, "message": "文章不存在", "data": None}), 404
    return jsonify({"code": 200, "message": "success", "data": article})


@articles_bp.route("/<article_id>", methods=["GET"])
def get_article_detail(article_id):
    """前台获取已发布文章详情，同时阅读量 +1"""
    article = Article.get_by_id(article_id, increment_views=True, published_only=True)
    if not article:
        return jsonify({"code": 404, "message": "文章不存在", "data": None}), 404

    return jsonify({"code": 200, "message": "success", "data": article})


@articles_bp.route("/", methods=["POST"])
@jwt_required
def create_article():
    """发布新文章或保存草稿"""
    data = request.get_json()
    if not data or not data.get("title"):
        return jsonify({"code": 400, "message": "文章标题不能为空", "data": None}), 400

    article_id = Article.create(data)
    return jsonify({
        "code": 201,
        "message": "创建成功",
        "data": {"id": article_id},
    }), 201


@articles_bp.route("/<article_id>", methods=["PUT"])
@jwt_required
def update_article(article_id):
    """编辑文章"""
    data = request.get_json()
    if not data:
        return jsonify({"code": 400, "message": "请求体不能为空", "data": None}), 400

    updated = Article.update(article_id, data)
    if not updated:
        return jsonify({"code": 404, "message": "文章不存在或无有效更新字段", "data": None}), 404

    return jsonify({"code": 200, "message": "更新成功", "data": None})


@articles_bp.route("/<article_id>", methods=["DELETE"])
@jwt_required
def delete_article(article_id):
    """软删除文章（移入回收站）"""
    deleted = Article.soft_delete(article_id)
    if not deleted:
        return jsonify({"code": 404, "message": "文章不存在", "data": None}), 404

    return jsonify({"code": 200, "message": "已移入回收站", "data": None})


@articles_bp.route("/<article_id>/restore", methods=["POST"])
@jwt_required
def restore_article(article_id):
    """从回收站恢复文章"""
    restored = Article.restore(article_id)
    if not restored:
        return jsonify({"code": 404, "message": "回收站中未找到该文章", "data": None}), 404

    return jsonify({"code": 200, "message": "恢复成功", "data": None})


@articles_bp.route("/<article_id>/permanent", methods=["DELETE"])
@jwt_required
def permanent_delete_article(article_id):
    """彻底删除文章"""
    deleted = Article.hard_delete(article_id)
    if not deleted:
        return jsonify({"code": 404, "message": "文章不存在", "data": None}), 404

    return jsonify({"code": 200, "message": "彻底删除成功", "data": None})
