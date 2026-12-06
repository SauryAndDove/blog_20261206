import re
from datetime import datetime, timezone
from bson import ObjectId
from bson.errors import InvalidId
from app.extensions import mongo


class Article:
    @staticmethod
    def _to_object_id(article_id):
        """将字符串安全转换为 ObjectId，格式非法则返回 None"""
        try:
            return ObjectId(article_id)
        except (InvalidId, TypeError):
            return None

    @staticmethod
    def _build_search_filter(keyword):
        pattern = re.escape(keyword.strip())
        return {
            "$or": [
                {"title": {"$regex": pattern, "$options": "i"}},
                {"summary": {"$regex": pattern, "$options": "i"}},
                {"content": {"$regex": pattern, "$options": "i"}},
            ]
        }

    @staticmethod
    def get_published_list(category=None, tag=None, keyword=None, page=1, per_page=10):
        """获取已发布且未删除的文章列表（支持分类、标签、关键词搜索和分页）"""
        page = max(1, page or 1)
        per_page = max(1, min(per_page or 10, 100))

        query = {"deleted_at": None, "is_published": True}
        if category:
            query["category"] = category
        if tag:
            query["tags"] = tag
        if keyword and keyword.strip():
            query.update(Article._build_search_filter(keyword))

        skip = (page - 1) * per_page
        total = mongo.db.articles.count_documents(query)

        cursor = (
            mongo.db.articles.find(query, {"content": 0})
            .sort("created_at", -1)
            .skip(skip)
            .limit(per_page)
        )
        return list(cursor), total

    @staticmethod
    def get_admin_list(status="all", category=None, keyword=None, page=1, per_page=10):
        """后台管理列表：status 支持 all / published / draft / trash"""
        page = max(1, page or 1)
        per_page = max(1, min(per_page or 10, 100))

        if status == "trash":
            query = {"deleted_at": {"$ne": None}}
        elif status == "published":
            query = {"deleted_at": None, "is_published": True}
        elif status == "draft":
            query = {"deleted_at": None, "is_published": False}
        else:
            query = {"deleted_at": None}

        if category:
            query["category"] = category
        if keyword and keyword.strip():
            query.update(Article._build_search_filter(keyword))

        skip = (page - 1) * per_page
        total = mongo.db.articles.count_documents(query)
        sort_field = "deleted_at" if status == "trash" else "updated_at"

        cursor = (
            mongo.db.articles.find(query, {"content": 0})
            .sort(sort_field, -1)
            .skip(skip)
            .limit(per_page)
        )
        return list(cursor), total

    @staticmethod
    def get_meta():
        """统计已发布文章的分类、标签、总数和总阅读量"""
        match_stage = {"$match": {"deleted_at": None, "is_published": True}}

        categories = list(mongo.db.articles.aggregate([
            match_stage,
            {"$group": {"_id": "$category", "count": {"$sum": 1}}},
            {"$project": {"_id": 0, "name": "$_id", "count": 1}},
            {"$sort": {"count": -1, "name": 1}},
        ]))

        tags = list(mongo.db.articles.aggregate([
            match_stage,
            {"$unwind": "$tags"},
            {"$group": {"_id": "$tags", "count": {"$sum": 1}}},
            {"$project": {"_id": 0, "name": "$_id", "count": 1}},
            {"$sort": {"count": -1, "name": 1}},
        ]))

        stats = list(mongo.db.articles.aggregate([
            match_stage,
            {"$group": {"_id": None, "total_articles": {"$sum": 1}, "total_views": {"$sum": "$views"}}},
        ]))
        summary = stats[0] if stats else {"total_articles": 0, "total_views": 0}

        return {
            "categories": categories,
            "tags": tags,
            "total_articles": summary.get("total_articles", 0),
            "total_views": summary.get("total_views", 0),
        }

    @staticmethod
    def get_archive():
        """按年月聚合已发布文章，供归档时间轴展示"""
        pipeline = [
            {"$match": {"deleted_at": None, "is_published": True}},
            {"$sort": {"created_at": -1}},
            {
                "$group": {
                    "_id": {"$dateToString": {"format": "%Y-%m", "date": "$created_at"}},
                    "articles": {
                        "$push": {
                            "_id": "$_id",
                            "title": "$title",
                            "category": "$category",
                            "tags": "$tags",
                            "created_at": "$created_at",
                        }
                    },
                }
            },
            {"$project": {"_id": 0, "month": "$_id", "articles": 1}},
            {"$sort": {"month": -1}},
        ]
        return list(mongo.db.articles.aggregate(pipeline))

    @staticmethod
    def get_by_id(article_id, increment_views=False, published_only=True):
        """获取单篇文章详情（前台仅查已发布且自增阅读量，后台可查草稿不自增）"""
        oid = Article._to_object_id(article_id)
        if not oid:
            return None

        query = {"_id": oid, "deleted_at": None}
        if published_only:
            query["is_published"] = True

        if increment_views:
            return mongo.db.articles.find_one_and_update(
                query,
                {"$inc": {"views": 1}},
                return_document=True,
            )
        return mongo.db.articles.find_one(query)

    @staticmethod
    def create(data):
        """创建新文章"""
        now = datetime.now(timezone.utc)
        article = {
            "title": data.get("title", "未命名"),
            "summary": data.get("summary", ""),
            "content": data.get("content", ""),
            "cover_image": data.get("cover_image", ""),
            "category": data.get("category", "默认分类"),
            "tags": data.get("tags", []),
            "views": 0,
            "is_published": data.get("is_published", True),
            "created_at": now,
            "updated_at": now,
            "deleted_at": None,
        }
        result = mongo.db.articles.insert_one(article)
        return str(result.inserted_id)

    @staticmethod
    def update(article_id, data):
        """更新文章（只更新允许修改的字段）"""
        oid = Article._to_object_id(article_id)
        if not oid:
            return False

        allowed_fields = [
            "title", "summary", "content", "cover_image",
            "category", "tags", "is_published",
        ]
        update_data = {k: data[k] for k in allowed_fields if k in data}
        if not update_data:
            return False

        update_data["updated_at"] = datetime.now(timezone.utc)
        result = mongo.db.articles.update_one(
            {"_id": oid, "deleted_at": None},
            {"$set": update_data},
        )
        return result.matched_count > 0

    @staticmethod
    def soft_delete(article_id):
        """软删除文章（移入回收站）"""
        oid = Article._to_object_id(article_id)
        if not oid:
            return False

        result = mongo.db.articles.update_one(
            {"_id": oid, "deleted_at": None},
            {"$set": {"deleted_at": datetime.now(timezone.utc)}},
        )
        return result.matched_count > 0

    @staticmethod
    def restore(article_id):
        """从回收站恢复文章"""
        oid = Article._to_object_id(article_id)
        if not oid:
            return False

        result = mongo.db.articles.update_one(
            {"_id": oid, "deleted_at": {"$ne": None}},
            {"$set": {"deleted_at": None, "updated_at": datetime.now(timezone.utc)}},
        )
        return result.matched_count > 0

    @staticmethod
    def hard_delete(article_id):
        """彻底删除文章"""
        oid = Article._to_object_id(article_id)
        if not oid:
            return False

        result = mongo.db.articles.delete_one({"_id": oid})
        return result.deleted_count > 0
