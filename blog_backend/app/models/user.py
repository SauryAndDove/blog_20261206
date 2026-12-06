from datetime import datetime, timezone
from bson import ObjectId
from bson.errors import InvalidId
from werkzeug.security import check_password_hash, generate_password_hash
from app.extensions import mongo

PLACEHOLDER_HASH = "backend_will_hash_this"


class User:
    @staticmethod
    def _to_object_id(user_id):
        try:
            return ObjectId(user_id)
        except (InvalidId, TypeError):
            return None

    @staticmethod
    def ensure_admin_password(init_password):
        """首次启动时将占位符密码替换为安全哈希；若无 admin 则自动创建。"""
        admin = mongo.db.users.find_one({"username": "admin"})
        if not admin:
            now = datetime.now(timezone.utc)
            mongo.db.users.insert_one({
                "username": "admin",
                "password_hash": generate_password_hash(init_password),
                "avatar": "https://api.dicebear.com/7.x/adventurer/svg?seed=admin",
                "last_login": None,
                "created_at": now,
            })
            return

        pw_hash = admin.get("password_hash", "")
        if not pw_hash or pw_hash == PLACEHOLDER_HASH:
            mongo.db.users.update_one(
                {"_id": admin["_id"]},
                {"$set": {"password_hash": generate_password_hash(init_password)}},
            )

    @staticmethod
    def find_by_username(username):
        return mongo.db.users.find_one({"username": username})

    @staticmethod
    def find_by_id(user_id):
        oid = User._to_object_id(user_id)
        if not oid:
            return None
        return mongo.db.users.find_one({"_id": oid})

    @staticmethod
    def verify_password(user, password):
        if not user or not user.get("password_hash"):
            return False
        return check_password_hash(user["password_hash"], password)

    @staticmethod
    def update_last_login(user_id):
        oid = User._to_object_id(user_id)
        if not oid:
            return
        mongo.db.users.update_one(
            {"_id": oid},
            {"$set": {"last_login": datetime.now(timezone.utc)}},
        )

    @staticmethod
    def update_password(user_id, new_password):
        oid = User._to_object_id(user_id)
        if not oid:
            return False
        result = mongo.db.users.update_one(
            {"_id": oid},
            {"$set": {"password_hash": generate_password_hash(new_password)}},
        )
        return result.matched_count > 0

    @staticmethod
    def update_profile(user_id, data):
        oid = User._to_object_id(user_id)
        if not oid:
            return False
        allowed = ["avatar"]
        update_data = {k: data[k] for k in allowed if k in data}
        if not update_data:
            return False
        result = mongo.db.users.update_one({"_id": oid}, {"$set": update_data})
        return result.matched_count > 0

    @staticmethod
    def to_public_dict(user):
        if not user:
            return None
        return {
            "id": str(user["_id"]),
            "username": user.get("username", ""),
            "avatar": user.get("avatar", ""),
            "last_login": user.get("last_login"),
            "created_at": user.get("created_at"),
        }
